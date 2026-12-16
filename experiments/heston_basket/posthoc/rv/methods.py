import time

import torch

from heston.controls import control_set, evaluate, fit_beta, means
from heston.measure import MAX_BATCH
from heston.model import geometric_moments
from rv.basis import Basis
from rv.kernel_x import launch


class ReviewMethod:
    def __init__(self, case, spec, device, directions=None, net=None, net_mean=None, degree=3):
        self.case = case
        self.spec = spec
        self.device = device
        self.kind = spec["sampler"]
        self.paths = MAX_BATCH
        self.batch = MAX_BATCH
        self.block = 32
        self.extra = spec.get("extra", False)
        self.own = None if directions is None else directions.float().to(device)
        self.net = net
        self.net_mean = net_mean
        self.columns = control_set(case, spec.get("controls", "multi_fit1d"))
        self.basis = None if self.own is None else Basis(self.own.shape[0], degree, device)
        m, s = geometric_moments(case)
        self.geo_mean, self.geo_sd = m, s
        self.all_directions = self.stack_directions()
        self.mu = None
        self.beta = None
        self.pilot_seconds = 0.0
        self.setup_extra = 0.0

    def stack_directions(self):
        parts = []
        if self.own is not None:
            parts.append(self.own)
        if self.net is not None:
            parts.append(self.net.directions.detach().float())
        return torch.cat(parts) if parts else None

    def has_controls(self):
        return True

    def standard_geo(self, features):
        return ((features["geo_log"] - self.geo_mean) / self.geo_sd).float()

    def own_projection(self, features):
        return features["projection"][:, :self.own.shape[0]]

    def net_column(self, features):
        y = features["projection"][:, -self.net.directions.shape[0]:]
        return self.net.output(y)

    def matrix(self, features):
        parts = [evaluate(self.columns, features).double()]
        if self.basis is not None:
            parts.append(self.basis.columns(self.standard_geo(features), self.own_projection(features)).double())
        if self.extra:
            parts.append(torch.stack([features["mix"], features["cond_geo"]], 1).double())
        if self.net is not None:
            parts.append(self.net_column(features).double().unsqueeze(1))
        return torch.cat(parts, 1)

    def column_means(self):
        mu = [means(self.columns, self.device)]
        if self.basis is not None:
            mu.append(torch.zeros(self.basis.size, dtype=torch.float64, device=self.device))
        if self.extra:
            mu.append(torch.zeros(2, dtype=torch.float64, device=self.device))
        if self.net is not None:
            mu.append(torch.tensor([self.net_mean], dtype=torch.float64, device=self.device))
        return torch.cat(mu)

    def features(self, size, seed, antithetic=False, block=64):
        return launch(self.case, size, self.device, seed=seed, antithetic=antithetic,
                      directions=self.all_directions, block=block, extra=self.extra)

    @torch.no_grad()
    def fit(self, pilot_paths, seed):
        torch.cuda.synchronize()
        start = time.perf_counter()
        payoffs, rows = [], []
        for b in range(0, pilot_paths, MAX_BATCH):
            f = self.features(min(MAX_BATCH, pilot_paths - b), seed * 4096 + b // MAX_BATCH)
            payoffs.append(f["payoff"])
            rows.append(self.matrix(f))
        self.mu = self.column_means()
        self.beta = fit_beta(torch.cat(payoffs), torch.cat(rows), self.mu)
        self.split_beta()
        torch.cuda.synchronize()
        self.pilot_seconds = time.perf_counter() - start

    def split_beta(self):
        k = len(self.columns)
        self.beta_base = self.beta[:k]
        self.mu_base = self.mu[:k]
        rest = self.beta[k:]
        if self.basis is not None:
            self.beta_basis = rest[:self.basis.size].float()
            rest = rest[self.basis.size:]
        if self.extra:
            self.beta_extra = rest[:2].float()
            rest = rest[2:]
        if self.net is not None:
            self.beta_net = rest[0].item()

    def control_value(self, f):
        value = (evaluate(self.columns, f).double() - self.mu_base) @ self.beta_base
        part = torch.zeros_like(f["payoff"])
        if self.basis is not None:
            part = part + self.basis.combine(self.standard_geo(f), self.own_projection(f), self.beta_basis)
        if self.extra:
            part = part + self.beta_extra[0] * f["mix"] + self.beta_extra[1] * f["cond_geo"]
        if self.net is not None:
            part = part + self.beta_net * (self.net_column(f) - self.net_mean)
        return value + part.double()

    @torch.no_grad()
    def price(self, seed):
        total = torch.zeros((), dtype=torch.float64, device=self.device)
        for index, start in enumerate(range(0, self.paths, self.batch)):
            stop = min(start + self.batch, self.paths)
            f = self.features(stop - start, seed * 4096 + index, self.kind == "antithetic", self.block)
            total += (f["payoff"].double() - self.control_value(f)).sum()
        return total.item() / self.paths

    def setup_seconds(self):
        return self.pilot_seconds + self.setup_extra
