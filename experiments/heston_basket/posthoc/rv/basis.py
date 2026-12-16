import itertools
import math

import torch

from heston.controls import control_set, evaluate, fit_beta, means
from heston.kernel import features_from_normals
from heston.model import date_index, mean_variance_per_step

KNOTS = tuple(-2.0 + 0.5 * j for j in range(9))


def dates_after(case):
    idx = date_index(case)
    return torch.tensor([sum(1 for i in idx if i >= k) for k in range(case.steps)], dtype=torch.float64)


def variance_weights(case):
    share = (dates_after(case) / case.dates) ** 2
    decay = 1 - case.kappa * case.dt
    out = torch.zeros(case.steps, dtype=torch.float64)
    for j in range(case.steps):
        k = torch.arange(j + 1, case.steps)
        out[j] = (share[k] * case.dt * decay ** (k - 1 - j)).sum()
    return out


def geo_direction(case):
    n = case.assets
    c = (1 + (n - 1) * case.correlation) ** 0.5
    root = (mean_variance_per_step(case) * case.dt).sqrt()
    weight = dates_after(case) / (n * case.dates) * root * c
    return torch.cat([weight, torch.zeros_like(weight)]) * math.sqrt(n)


def variance_direction(case):
    n = case.assets
    c = (1 + (n - 1) * case.correlation) ** 0.5
    g = case.spot_vol_corr
    root = (mean_variance_per_step(case) * case.dt).sqrt()
    weight = variance_weights(case) * case.volvol * root / n
    return torch.cat([weight * g * c, weight * (1 - g * g) ** 0.5]) * math.sqrt(n)


def average_normals(case, xi):
    n = case.assets
    return torch.cat([xi[..., :n].sum(-1), xi[..., n:].sum(-1)], 0).T.double() / math.sqrt(n)


def full_direction(case, u):
    n, s = case.assets, case.steps
    asset = (u[:s] / math.sqrt(n)).view(-1, 1).expand(s, n)
    vol = (u[s:] / math.sqrt(n)).view(-1, 1).expand(s, n)
    return torch.cat([asset, vol], 1)


def orthonormal(vectors):
    q, _ = torch.linalg.qr(torch.stack(vectors, 1))
    sign = torch.sign((q * torch.stack(vectors, 1)).sum(0))
    return q * sign


def pair_residual_hessian(case, controls, paths, seed, device, chunk=32768):
    gen = torch.Generator(device=device)
    gen.manual_seed(seed)
    columns = control_set(case, controls)
    mu = means(columns, device)
    store = []
    for _ in range(0, paths, chunk):
        xi = torch.randn(case.steps, chunk, 2 * case.assets, generator=gen, device=device)
        pay, ctrl = [], []
        for sign in (1.0, -1.0):
            f = features_from_normals(case, sign * xi)
            pay.append(f["payoff"].double())
            ctrl.append(evaluate(columns, f).double())
        store.append((average_normals(case, xi).float(), 0.5 * (pay[0] + pay[1]), 0.5 * (ctrl[0] + ctrl[1])))
    beta = fit_beta(torch.cat([s[1] for s in store]), torch.cat([s[2] for s in store]), mu)
    dim = 2 * case.steps
    h = torch.zeros(dim, dim, dtype=torch.float64, device=device)
    total = 0.0
    for u, p, c in store:
        r = p - (c - mu) @ beta
        u = u.double()
        h += (r.unsqueeze(1) * u).T @ u
        total += r.sum().item()
    return h / paths - total / paths * torch.eye(dim, dtype=torch.float64, device=device)


def phd_vectors(case, controls, count, paths, seed, device):
    h = pair_residual_hessian(case, controls, paths, seed, device)
    values, vectors = torch.linalg.eigh(h)
    order = torch.argsort(values.abs(), descending=True)[:count]
    return [vectors[:, j].cpu() for j in order.tolist()], values[order].tolist()


def review_directions(case, use_variance, phd):
    vectors = [geo_direction(case)]
    if use_variance:
        vectors.append(variance_direction(case))
    vectors += list(phd)
    q = orthonormal(vectors)
    return torch.stack([full_direction(case, q[:, j]) for j in range(1, q.shape[1])])


def network_directions(case, net):
    w = net.directions.detach().double().cpu().flatten(1)
    geo = full_direction(case, geo_direction(case)).flatten()
    q = orthonormal([geo] + list(w))
    return q[:, 1:].T.reshape(-1, case.steps, 2 * case.assets)


def hermite_table(y, degree):
    out = [torch.ones_like(y), y]
    for j in range(1, degree):
        out.append(y * out[j] - j * out[j - 1])
    return torch.stack(out[:degree + 1], -1)


def multi_indices(count, degree):
    return [p for p in itertools.product(range(degree + 1), repeat=count) if 0 < sum(p) <= degree]


class Basis:
    def __init__(self, count, degree, device):
        self.count = count
        self.degree = degree
        self.index = torch.tensor(multi_indices(count, degree), device=device)
        self.knots = torch.tensor(KNOTS, device=device)
        self.pairs = [(i, j) for i in range(count) for j in range(i + 1, count)]
        self.size = len(self.index) + (1 + len(KNOTS)) * self.factor_count()

    def factor_count(self):
        return 2 * self.count + len(self.pairs)

    def factors(self, ys):
        cols = []
        for j in range(self.count):
            y = ys[:, j]
            cols += [y, y * y - 1]
        for i, j in self.pairs:
            cols.append(ys[:, i] * ys[:, j])
        return torch.stack(cols, 1)

    def hinges(self, e1):
        return torch.cat([e1.unsqueeze(1), torch.relu(e1.unsqueeze(1) - self.knots)], 1)

    def polynomial(self, ys):
        table = hermite_table(ys, self.degree)
        picked = table[:, torch.arange(self.count, device=ys.device), self.index]
        return picked.prod(-1)

    def columns(self, e1, ys):
        cross = self.hinges(e1).unsqueeze(2) * self.factors(ys).unsqueeze(1)
        return torch.cat([self.polynomial(ys), cross.flatten(1)], 1)

    def combine(self, e1, ys, beta):
        poly = len(self.index)
        weights = beta[poly:].view(1 + len(KNOTS), self.factor_count())
        return self.polynomial(ys) @ beta[:poly] + ((self.hinges(e1) @ weights) * self.factors(ys)).sum(1)
