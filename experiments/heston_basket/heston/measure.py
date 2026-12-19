import math
import os
import subprocess
import time

import numpy as np
import torch

from heston.controls import control_set, evaluate, fit_beta, means
from heston.kernel import features_from_normals, launch
from heston.samplers import FullSobol, LeadingSobol

MAX_BATCH = 1 << 18


class Method:
    def __init__(self, case, spec, device, setup_seed, net=None, net_mean=None, net_extra=None):
        self.case = case
        self.spec = spec
        self.device = device
        self.net = net
        self.net_mean = net_mean
        self.net_extra = net_extra
        self.kind = spec["sampler"]
        self.paths = spec.get("paths", MAX_BATCH)
        self.batch = min(self.paths, MAX_BATCH)
        self.block = 32
        torch.cuda.synchronize()
        start = time.perf_counter()
        self.sampler = None
        if self.kind == "rqmc_lead":
            self.sampler = LeadingSobol(case, spec["lead"], self.paths, setup_seed, device)
        elif self.kind == "rqmc_full":
            self.sampler = FullSobol(case, self.paths, setup_seed, device)
        self.columns = control_set(case, spec.get("controls", "none"))
        self.mu = None
        self.beta = None
        self.pilot_seconds = 0.0
        torch.cuda.synchronize()
        self.sampler_seconds = time.perf_counter() - start

    def directions(self):
        return None if self.net is None else self.net.directions.detach()

    def network_column(self, features):
        extra = None if self.net_extra is None else self.net_extra.expand(features["projection"].shape[0], -1)
        return self.net.output(features["projection"], extra)

    def matrix(self, features):
        parts = []
        c = evaluate(self.columns, features)
        if c is not None:
            parts.append(c)
        if self.net is not None:
            parts.append(self.network_column(features).unsqueeze(1))
        return torch.cat(parts, 1) if parts else None

    def has_controls(self):
        return bool(self.columns) or self.net is not None

    @torch.no_grad()
    def fit(self, pilot_paths, seed):
        if not self.has_controls():
            return
        torch.cuda.synchronize()
        start = time.perf_counter()
        mu = means(self.columns, self.device)
        if self.net is not None:
            mu = torch.cat([mu, torch.tensor([self.net_mean], dtype=torch.float64, device=self.device)])
        payoffs, rows = [], []
        for b in range(0, pilot_paths, MAX_BATCH):
            size = min(MAX_BATCH, pilot_paths - b)
            f = launch(self.case, size, self.device, seed=seed * 4096 + b // MAX_BATCH, directions=self.directions())
            payoffs.append(f["payoff"])
            rows.append(self.matrix(f))
        self.mu = mu
        self.beta = fit_beta(torch.cat(payoffs), torch.cat(rows), mu)
        torch.cuda.synchronize()
        self.pilot_seconds = time.perf_counter() - start

    def batch_features(self, seed, index, start, stop, shift, gen):
        if self.kind in ("plain", "antithetic"):
            return launch(self.case, stop - start, self.device, seed=seed * 4096 + index,
                          antithetic=self.kind == "antithetic", directions=self.directions(), block=self.block)
        xi = self.sampler.batch(start, stop, shift, gen)
        return features_from_normals(self.case, xi, directions=self.directions(), block=self.block)

    @torch.no_grad()
    def price(self, seed):
        gen = torch.Generator(device=self.device)
        gen.manual_seed(seed)
        shift = self.sampler.shift(gen) if self.sampler is not None else None
        total = torch.zeros((), dtype=torch.float64, device=self.device)
        for index, start in enumerate(range(0, self.paths, self.batch)):
            stop = min(start + self.batch, self.paths)
            f = self.batch_features(seed, index, start, stop, shift, gen)
            value = f["payoff"].double()
            if self.has_controls():
                value = value - (self.matrix(f).double() - self.mu) @ self.beta
            total += value.sum()
        return total.item() / self.paths

    def setup_seconds(self):
        return self.sampler_seconds + self.pilot_seconds


def timed(method, seed):
    torch.cuda.synchronize()
    start = time.perf_counter()
    value = method.price(seed)
    torch.cuda.synchronize()
    return value, time.perf_counter() - start


def tune(method, seed, candidates=(1 << 15, 1 << 16, 1 << 17, 1 << 18), blocks=(32, 64), reps=3):
    best = None
    for batch in candidates:
        if batch > method.paths:
            continue
        if method.kind == "antithetic" and batch % 2:
            continue
        for block in blocks:
            method.batch, method.block = batch, block
            timed(method, seed)
            t = min(timed(method, seed + 1 + r)[1] for r in range(reps))
            if best is None or t < best[0]:
                best = (t, batch, block)
    method.batch, method.block = best[1], best[2]
    return {"batch": best[1], "block": best[2], "seconds": best[0]}


def replicate(method, first_seed, count, warmup=3):
    for r in range(warmup):
        timed(method, first_seed + count + r)
    values, seconds = [], []
    for r in range(count):
        v, t = timed(method, first_seed + r)
        values.append(v)
        seconds.append(t)
    return values, seconds


def efficiency(values, seconds):
    return 1.0 / (np.var(values, ddof=1) * np.mean(seconds))


def bootstrap_ratio(top, bottom, resamples, seed, extra_top=0.0, extra_bottom=0.0, target=None):
    rng = np.random.default_rng(seed)
    out = []
    for values, seconds, extra in ((top[0], top[1], extra_top), (bottom[0], bottom[1], extra_bottom)):
        v = np.asarray(values)
        s = np.asarray(seconds)
        idx = rng.integers(0, len(v), size=(resamples, len(v)))
        var = v[idx].var(axis=1, ddof=1)
        mean_t = s[idx].mean(axis=1)
        if target is None:
            out.append(1.0 / (var * mean_t))
        else:
            out.append(1.0 / (var * mean_t / target ** 2 + extra))
    ratio = out[0] / out[1]
    return float(np.percentile(ratio, 2.5)), float(np.percentile(ratio, 97.5))


def gpu_others():
    try:
        text = subprocess.run(["nvidia-smi", "--query-compute-apps=pid", "--format=csv,noheader"],
                              capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    pids = [int(x) for x in text.split() if x.strip().isdigit()]
    return [p for p in pids if p != os.getpid()]


def gpu_utilization():
    try:
        text = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                              capture_output=True, text=True, timeout=30).stdout
        return int(text.strip().split()[0])
    except (OSError, subprocess.SubprocessError, ValueError, IndexError):
        return None


def summary(values, seconds, reference=None, reference_se=0.0):
    v = np.asarray(values)
    out = {
        "mean": float(v.mean()),
        "variance": float(v.var(ddof=1)),
        "seconds": float(np.mean(seconds)),
        "efficiency": float(efficiency(values, seconds)),
        "replications": len(v),
    }
    if reference is not None:
        se = math.sqrt(out["variance"] / len(v) + reference_se ** 2)
        out["bias_z"] = (out["mean"] - reference) / se
        half = 1.96 * math.sqrt(out["variance"])
        out["coverage"] = float(np.mean(np.abs(v - reference) <= half))
    return out
