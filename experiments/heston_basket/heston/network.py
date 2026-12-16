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


def legendre_nodes(panels, order=4, limit=7.0):
    x, w = np.polynomial.legendre.leggauss(order)
    edges = np.linspace(-limit, limit, panels + 1)
    h = edges[1] - edges[0]
    nodes = (edges[:-1, None] + (x[None, :] + 1) * h / 2).ravel()
    weights = np.tile(w * h / 2, panels) * np.exp(-0.5 * nodes ** 2) / math.sqrt(2 * math.pi)
    return torch.tensor(nodes), torch.tensor(weights)


def tensor_grid(dims, nodes, weights):
    points = torch.cartesian_prod(*([nodes] * dims)).view(-1, dims)
    weight = torch.cartesian_prod(*([weights] * dims)).view(-1, dims).prod(1)
    return points, weight


@torch.no_grad()
def quadrature_mean(net, panels, extra=None, chunk=1 << 20):
    device = net.directions.device
    root = gram_root(net).to(device)
    dims = root.shape[0]
    nodes, weights = (t.to(device) for t in legendre_nodes(panels))
    if dims == 1:
        blocks = [(nodes.view(-1, 1), weights)]
    else:
        rest, rest_w = tensor_grid(dims - 1, nodes, weights)
        blocks = ((torch.cat([x.expand(rest.shape[0], 1), rest], 1), w * rest_w) for x, w in zip(nodes, weights))
    total = torch.zeros((), dtype=torch.float64, device=device)
    for points, pw in blocks:
        for start in range(0, points.shape[0], chunk):
            y = (points[start:start + chunk] @ root.T).float()
            e = None if extra is None else extra.to(device).float().expand(y.shape[0], -1)
            total += (net.output(y, e).double() * pw[start:start + chunk]).sum()
    return total.item()


def default_panels(dims):
    return {1: 8192, 2: 1024, 3: 128, 4: 48}[dims]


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
