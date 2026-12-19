import math
from dataclasses import dataclass, replace

import torch


@dataclass(frozen=True)
class Case:
    name: str
    assets: int
    spot: float
    strike: float
    rate: float
    expiry: float
    dates: int
    steps_per_date: int
    correlation: float
    v0: float
    theta: float
    kappa: float
    volvol: float
    spot_vol_corr: float

    @property
    def steps(self):
        return self.dates * self.steps_per_date

    @property
    def dt(self):
        return self.expiry / self.steps

    @property
    def dims(self):
        return 2 * self.assets * self.steps

    def with_values(self, **changes):
        return replace(self, **changes)


def case_from_config(name, values):
    return Case(name=name, **values)


def date_index(case):
    return [case.steps_per_date * (j + 1) - 1 for j in range(case.dates)]


def correlate(xi, rho):
    n = xi.shape[-1]
    a = (1 - rho) ** 0.5
    c = (1 + (n - 1) * rho) ** 0.5
    return a * xi + (c - a) * xi.mean(-1, keepdim=True)


def decorrelate(asset, rho):
    n = asset.shape[-1]
    a = (1 - rho) ** 0.5
    c = (1 + (n - 1) * rho) ** 0.5
    return asset / a + (1 / c - 1 / a) * asset.mean(-1, keepdim=True)


def mean_variance_per_step(case):
    t = torch.arange(case.steps + 1, dtype=torch.float64) * case.dt
    decay = (torch.exp(-case.kappa * t[:-1]) - torch.exp(-case.kappa * t[1:])) / case.kappa
    integral = case.theta * case.dt + (case.v0 - case.theta) * decay
    return integral / case.dt


def heston_log_paths(case, asset, vol_noise):
    dt = case.dt
    g = case.spot_vol_corr
    w = g * asset + (1 - g * g) ** 0.5 * vol_noise
    v = torch.zeros_like(asset[0]) + case.v0
    positive = []
    for k in range(case.steps):
        p = v.clamp(min=0)
        positive.append(p)
        v = v + case.kappa * (case.theta - p) * dt + case.volvol * torch.sqrt(p * dt) * w[k]
    p = torch.stack(positive)
    return torch.cumsum((case.rate - 0.5 * p) * dt + torch.sqrt(p * dt) * asset, 0)


def bs_log_paths(case, asset):
    var = mean_variance_per_step(case).to(asset.device, asset.dtype).view(-1, 1, 1)
    dt = case.dt
    return torch.cumsum((case.rate - 0.5 * var) * dt + torch.sqrt(var * dt) * asset, 0)


def basket_features(case, asset, vol_noise):
    idx = date_index(case)
    discount = math.exp(-case.rate * case.expiry)
    heston = heston_log_paths(case, asset, vol_noise)[idx]
    bs = bs_log_paths(case, asset)[idx]
    arithmetic = case.spot * torch.exp(heston).mean((0, 2))
    return {
        "payoff": discount * torch.relu(arithmetic - case.strike),
        "arithmetic": discount * arithmetic,
        "bs_arithmetic": discount * case.spot * torch.exp(bs).mean((0, 2)),
        "geo_log": math.log(case.spot) + bs.mean((0, 2)),
    }


def normal_cdf(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def geometric_moments(case):
    var = mean_variance_per_step(case).tolist()
    idx = date_index(case)
    cumulative = []
    total = 0.0
    for v in var:
        total += v * case.dt
        cumulative.append(total)
    sigma = [cumulative[i] for i in idx]
    times = [(i + 1) * case.dt for i in idx]
    d = case.dates
    m = math.log(case.spot) + sum(case.rate * t - 0.5 * s for t, s in zip(times, sigma)) / d
    rho_bar = (1 + (case.assets - 1) * case.correlation) / case.assets
    cov = sum(sigma[min(j, l)] for j in range(d) for l in range(d)) / (d * d)
    return m, math.sqrt(rho_bar * cov)


def geometric_call(case, strike):
    m, s = geometric_moments(case)
    d1 = (m - math.log(strike) + s * s) / s
    d2 = d1 - s
    forward = math.exp(m + 0.5 * s * s)
    return math.exp(-case.rate * case.expiry) * (forward * normal_cdf(d1) - strike * normal_cdf(d2))


def arithmetic_mean(case):
    idx = date_index(case)
    times = [(i + 1) * case.dt for i in idx]
    growth = sum(math.exp(case.rate * t) for t in times) / case.dates
    return math.exp(-case.rate * case.expiry) * case.spot * growth
