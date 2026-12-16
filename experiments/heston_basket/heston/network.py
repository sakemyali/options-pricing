import itertools
import math
import time

import numpy as np
import torch

from heston.kernel import features_from_normals


class DirectionNet(torch.nn.Module):
    def __init__(self, steps, width_in, directions, width, depth, extra=0):
        super().__init__()
        self.directions = torch.nn.Parameter(torch.randn(directions, steps, width_in) / math.sqrt(steps * width_in))
        layers = []
        size = directions + extra
        for _ in range(depth):
            layers += [torch.nn.Linear(size, width), torch.nn.SiLU()]
            size = width
        layers.append(torch.nn.Linear(size, 1))
        self.head = torch.nn.Sequential(*layers)
        self.register_buffer("offset", torch.zeros(()))
        self.register_buffer("scale", torch.ones(()))

    def project(self, xi):
        return torch.einsum("smk,dsk->md", xi, self.directions)

    def output(self, y, extra=None):
        inputs = y if extra is None else torch.cat([y, extra], 1)
        return self.offset + self.scale * self.head(inputs).squeeze(1)

    def forward(self, xi, extra=None):
        return self.output(self.project(xi), extra)


def count_parameters(net):
    return sum(p.numel() for p in net.parameters())


def gram_root(net):
    w = net.directions.detach().double().flatten(1)
    values, vectors = torch.linalg.eigh(w @ w.T)
    return vectors * values.clamp(min=0).sqrt()


def hermite_grid(dims, nodes):
    x, w = np.polynomial.hermite_e.hermegauss(nodes)
    w = w / w.sum()
    points = np.array(list(itertools.product(x, repeat=dims)))
    weights = np.prod(np.array(list(itertools.product(w, repeat=dims))), axis=1)
    return torch.tensor(points), torch.tensor(weights)


@torch.no_grad()
def quadrature_mean(net, nodes, extra=None, chunk=1 << 18):
    root = gram_root(net)
    points, weights = hermite_grid(root.shape[0], nodes)
    device = net.directions.device
    y = (points @ root.cpu().T).float().to(device)
    weights = weights.to(device)
    total = torch.zeros((), dtype=torch.float64, device=device)
    for start in range(0, y.shape[0], chunk):
        part = y[start:start + chunk]
        e = None if extra is None else extra.to(device).float().expand(part.shape[0], -1)
        total += (net.output(part, e).double() * weights[start:start + chunk]).sum()
    return total.item()


def default_nodes(dims):
    return {1: 100, 2: 80, 3: 40, 4: 24}[dims]


@torch.no_grad()
def brute_force_mean(net, paths, gen, extra=None, chunk=1 << 20):
    root = gram_root(net).float()
    device = net.directions.device
    total, square = 0.0, 0.0
    done = 0
    while done < paths:
        b = min(chunk, paths - done)
        y = torch.randn(b, root.shape[0], generator=gen, device=device) @ root.T
        e = None if extra is None else extra.to(device).float().expand(b, -1)
        h = net.output(y, e).double()
        total += h.sum().item()
        square += (h * h).sum().item()
        done += b
    mean = total / paths
    return mean, math.sqrt(max(square / paths - mean * mean, 0.0) / paths)


def train(net, case, target, steps, batch, seed, lr=1e-3, sample_params=None, log_every=500):
    device = net.directions.device
    gen = torch.Generator(device=device)
    gen.manual_seed(seed)
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, steps)
    history = []
    torch.cuda.synchronize()
    start = time.perf_counter()
    for step in range(steps):
        xi = torch.randn(case.steps, batch, 2 * case.assets, generator=gen, device=device)
        params, extra = (None, None) if sample_params is None else sample_params(batch, gen)
        with torch.no_grad():
            y = target(features_from_normals(case, xi, params=params), params)
        if step == 0:
            net.offset.fill_(y.mean().item())
            net.scale.fill_(y.std().item())
        loss = torch.mean((net(xi, extra) - y) ** 2)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        sched.step()
        if step % log_every == 0 or step == steps - 1:
            history.append((step, loss.item() / y.var().item()))
    torch.cuda.synchronize()
    return time.perf_counter() - start, history
