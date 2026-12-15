import argparse
import copy
import json
import math
import time

import torch


def parse_args():
    p = argparse.ArgumentParser(description="Train a hedge network for an arithmetic Asian call.")
    p.add_argument("--spot", type=float, default=100.0)
    p.add_argument("--strike", type=float, default=100.0)
    p.add_argument("--rate", type=float, default=0.05)
    p.add_argument("--vol", type=float, default=0.20)
    p.add_argument("--expiry", type=float, default=1.0)
    p.add_argument("--dates", type=int, default=12)
    p.add_argument("--width", type=int, default=32)
    p.add_argument("--depth", type=int, default=2)
    p.add_argument("--steps", type=int, default=3000)
    p.add_argument("--batch", type=int, default=32768)
    p.add_argument("--lr", type=float, default=3e-3)
    p.add_argument("--seed", type=int, default=2024)
    p.add_argument("--target", choices=["payoff", "residual"], default="payoff")
    p.add_argument("--weights", required=True)
    p.add_argument("--reference", default=None)
    p.add_argument("--info", required=True)
    return p.parse_args()


def build_network(width, depth):
    layers = []
    size = 3
    for _ in range(depth):
        layers += [torch.nn.Linear(size, width), torch.nn.Tanh()]
        size = width
    layers.append(torch.nn.Linear(size, 1))
    return torch.nn.Sequential(*layers)


def simulate(a, batch, gen, device):
    n = a.dates
    dt = a.expiry / n
    z = torch.randn(batch, n, generator=gen, device=device)
    steps = (a.rate - 0.5 * a.vol ** 2) * dt + a.vol * math.sqrt(dt) * z
    first = torch.full((batch, 1), a.spot, device=device)
    spots = torch.cat([first, a.spot * torch.exp(torch.cumsum(steps, dim=1))], dim=1)
    times = torch.arange(n + 1, device=device) * dt
    discounted = spots * torch.exp(-a.rate * times)
    sums = torch.cumsum(spots[:, 1:], dim=1)
    counts = torch.arange(1, n, device=device)
    averages = torch.cat([spots[:, :1], sums[:, :-1] / counts], dim=1)
    fraction = (torch.arange(n, device=device) / n).expand(batch, n)
    inputs = torch.stack([fraction,
                          torch.log(spots[:, :-1] / a.strike),
                          torch.log(averages / a.strike)], dim=-1)
    discount = math.exp(-a.rate * a.expiry)
    payoff = discount * torch.relu(sums[:, -1] / n - a.strike)
    geometric = discount * torch.relu(torch.exp(torch.log(spots[:, 1:]).mean(dim=1)) - a.strike)
    return inputs, discounted.diff(dim=1), payoff, geometric


def residual(net, beta, batch):
    inputs, increments, payoff, geometric = batch
    hedge = net(inputs).squeeze(-1)
    return payoff - beta * geometric - (hedge * increments).sum(dim=1)


def train(a, net, beta, device):
    gen = torch.Generator(device=device).manual_seed(a.seed)
    params = list(net.parameters()) + ([beta] if beta.requires_grad else [])
    opt = torch.optim.Adam(params, lr=a.lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, a.steps)
    for _ in range(a.steps):
        loss = residual(net, beta, simulate(a, a.batch, gen, device)).var()
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
    return loss.item()


def check_ratio(a, net, beta, device):
    gen = torch.Generator(device=device).manual_seed(a.seed + 1)
    with torch.no_grad():
        batch = simulate(a, 1 << 20, gen, device)
        return (batch[2].var() / residual(net, beta, batch).var()).item()


def write_weights(net, path):
    linear = [m for m in net if isinstance(m, torch.nn.Linear)]
    with open(path, "w") as f:
        f.write(f"{len(linear)}\n")
        for layer in linear:
            w = layer.weight.detach().double().cpu()
            b = layer.bias.detach().double().cpu()
            f.write(f"{w.shape[1]} {w.shape[0]}\n")
            for row in w:
                f.write(" ".join(f"{v:.17g}" for v in row.tolist()) + "\n")
            f.write(" ".join(f"{v:.17g}" for v in b.tolist()) + "\n")


def write_reference(net, path, seed):
    gen = torch.Generator().manual_seed(seed)
    points = torch.cat([torch.rand(32, 1, generator=gen, dtype=torch.float64),
                        0.3 * torch.randn(32, 2, generator=gen, dtype=torch.float64)], dim=1)
    model = copy.deepcopy(net).double().cpu()
    with torch.no_grad():
        values = model(points).squeeze(-1)
    with open(path, "w") as f:
        for x, y in zip(points.tolist(), values.tolist()):
            f.write(" ".join(f"{v:.17g}" for v in x + [y]) + "\n")


def main():
    a = parse_args()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.manual_seed(a.seed)
    net = build_network(a.width, a.depth).to(device)
    beta = torch.tensor(1.0 if a.target == "residual" else 0.0, device=device,
                        requires_grad=a.target == "residual")
    if device == "cuda":
        torch.cuda.synchronize()
    start = time.perf_counter()
    final_loss = train(a, net, beta, device)
    if device == "cuda":
        torch.cuda.synchronize()
    seconds = time.perf_counter() - start
    ratio = check_ratio(a, net, beta, device)
    write_weights(net, a.weights)
    if a.reference:
        write_reference(net, a.reference, a.seed + 2)
    info = dict(vars(a), device=torch.cuda.get_device_name() if device == "cuda" else "cpu",
                train_seconds=seconds, final_loss=final_loss, check_variance_ratio=ratio, geometric_beta=beta.item(),
                parameters=sum(p.numel() for p in net.parameters()), torch=torch.__version__)
    with open(a.info, "w") as f:
        json.dump(info, f, indent=2)
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
