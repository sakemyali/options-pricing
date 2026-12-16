import math

import torch

from heston.model import arithmetic_mean, geometric_call, geometric_moments, normal_cdf

GEO_STRIKES = (1.0, 0.9, 1.1)
KNOTS = 24


def normal_density(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def hinge_mean(knot):
    return normal_density(knot) - knot * (1 - normal_cdf(knot))


def knots():
    return [3.0 * (2 * j / (KNOTS - 1) - 1) for j in range(KNOTS)]


def geo_call_column(case, features, strike):
    discount = math.exp(-case.rate * case.expiry)
    return discount * torch.relu(torch.exp(features["geo_log"]) - strike)


def control_set(case, name, strike=None):
    k = case.strike if strike is None else strike
    m, s = geometric_moments(case)
    columns = []
    if name in ("geo", "multi", "multi_fit1d"):
        columns.append(("geo_call", lambda f: geo_call_column(case, f, k), geometric_call(case, k)))
    if name in ("multi", "multi_fit1d"):
        for scale in GEO_STRIKES[1:]:
            columns.append((f"geo_call_{scale}", lambda f, x=scale * k: geo_call_column(case, f, x),
                            geometric_call(case, scale * k)))
        columns.append(("arithmetic", lambda f: f["arithmetic"], arithmetic_mean(case)))
        columns.append(("bs_arithmetic", lambda f: f["bs_arithmetic"], arithmetic_mean(case)))
    if name in ("fit1d", "multi_fit1d"):
        columns.append(("y", lambda f: (f["geo_log"] - m) / s, 0.0))
        for j, knot in enumerate(knots()):
            columns.append((f"hinge_{j}", lambda f, q=knot: torch.relu((f["geo_log"] - m) / s - q),
                            hinge_mean(knot)))
    return columns


def evaluate(columns, features):
    if not columns:
        return None
    return torch.stack([fn(features) for _, fn, _ in columns], 1)


def means(columns, device):
    return torch.tensor([mu for _, _, mu in columns], dtype=torch.float64, device=device)


def fit_beta(payoff, controls, mu):
    x = controls.double() - mu
    y = payoff.double()
    design = torch.cat([torch.ones_like(y).unsqueeze(1), x], 1)
    gram = design.T @ design
    rhs = design.T @ y
    ridge = 1e-10 * torch.trace(gram) / gram.shape[0]
    solution = torch.linalg.solve(gram + ridge * torch.eye(gram.shape[0], device=gram.device, dtype=gram.dtype), rhs)
    return solution[1:]
