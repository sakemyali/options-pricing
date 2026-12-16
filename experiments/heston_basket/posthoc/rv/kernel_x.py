import math

import torch
import triton
import triton.language as tl


@triton.jit
def _paths(xa_ptr, xv_ptr, step_stride, path_stride, seed, antithetic,
           out_ptr, w_ptr, y_ptr, v0_ptr, theta_ptr, rho_ptr, param_stride, decay_ptr,
           paths, steps, steps_per_date, dt, kappa, volvol, spot_vol_corr, rate,
           dates, alpha0, alpha1, cond0, cond1,
           EXTRA: tl.constexpr, GENERATE: tl.constexpr, WRITE: tl.constexpr, DIRS: tl.constexpr, DPAD: tl.constexpr,
           ASSETS: tl.constexpr, PADDED: tl.constexpr, BLOCK: tl.constexpr):
    rows = tl.program_id(0) * BLOCK + tl.arange(0, BLOCK)
    cols = tl.arange(0, PADDED)
    dirs = tl.arange(0, DPAD)
    row_ok = rows < paths
    col_ok = cols < ASSETS
    ok = row_ok[:, None] & col_ok[None, :]
    half = paths // 2
    source = tl.where(antithetic & (rows >= half), rows - half, rows)
    sign = tl.where(antithetic & (rows >= half), -1.0, 1.0)
    v0 = tl.load(v0_ptr + rows * param_stride, mask=row_ok, other=0.04)
    theta = tl.load(theta_ptr + rows * param_stride, mask=row_ok, other=0.04)
    rho = tl.load(rho_ptr + rows * param_stride, mask=row_ok, other=0.5)
    a = tl.sqrt(1.0 - rho)
    c = tl.sqrt(1.0 + (ASSETS - 1) * rho)
    side = tl.sqrt(1.0 - spot_vol_corr * spot_vol_corr)
    v = tl.zeros((BLOCK, PADDED), tl.float32) + v0[:, None]
    log_h = tl.zeros((BLOCK, PADDED), tl.float32)
    log_b = tl.zeros((BLOCK, PADDED), tl.float32)
    sum_h = tl.zeros((BLOCK, PADDED), tl.float64)
    sum_b = tl.zeros((BLOCK, PADDED), tl.float64)
    sum_g = tl.zeros((BLOCK, PADDED), tl.float32)
    y = tl.zeros((BLOCK, DPAD), tl.float32)
    geo_h = tl.zeros((BLOCK, PADDED), tl.float32)
    mix = tl.zeros((BLOCK, PADDED), tl.float32)
    cond_m = tl.zeros((BLOCK, PADDED), tl.float32)
    cond_v = tl.zeros((BLOCK,), tl.float32)
    for pair in range(steps // 2):
        if GENERATE:
            offset = (pair * paths + source[:, None]) * ASSETS + cols[None, :]
            n1, n2, n3, n4 = tl.randn4x(seed, offset)
        for j in tl.static_range(2):
            s = 2 * pair + j
            where = s * step_stride + rows[:, None] * path_stride + cols[None, :]
            if GENERATE:
                if j == 0:
                    xa = tl.where(ok, sign[:, None] * n1, 0.0)
                    xv = tl.where(ok, sign[:, None] * n2, 0.0)
                else:
                    xa = tl.where(ok, sign[:, None] * n3, 0.0)
                    xv = tl.where(ok, sign[:, None] * n4, 0.0)
                if WRITE:
                    tl.store(xa_ptr + where, xa, mask=ok)
                    tl.store(xv_ptr + where, xv, mask=ok)
            else:
                xa = tl.load(xa_ptr + where, mask=ok, other=0.0)
                xv = tl.load(xv_ptr + where, mask=ok, other=0.0)
            for d in tl.static_range(DIRS):
                row = w_ptr + (d * steps + s) * (2 * ASSETS) + cols
                wa = tl.load(row, mask=col_ok, other=0.0)
                wv = tl.load(row + ASSETS, mask=col_ok, other=0.0)
                part = tl.sum(xa * wa[None, :] + xv * wv[None, :], 1)
                y += tl.where(dirs[None, :] == d, part[:, None], 0.0)
            mean = tl.sum(xa, 1) / ASSETS
            asset = tl.where(ok, a[:, None] * xa + (c - a)[:, None] * mean[:, None], 0.0)
            w = spot_vol_corr * asset + side * xv
            p = tl.maximum(v, 0.0)
            root = tl.sqrt(p * dt)
            log_h += (rate - 0.5 * p) * dt + root * asset
            v += kappa * (theta[:, None] - p) * dt + volvol * root * w
            var = theta + (v0 - theta) * tl.load(decay_ptr + s) / dt
            log_b += ((rate - 0.5 * var) * dt)[:, None] + tl.sqrt(var * dt)[:, None] * asset
            if EXTRA:
                share = (dates - s // steps_per_date) * 1.0
                step = (rate - 0.5 * p) * dt + root * asset
                geo_h += share * step
                mix += share * (root - tl.sqrt(var * dt)[:, None]) * asset
                w_mean = tl.sum(tl.where(ok, w, 0.0), 1) / ASSETS
                root_ok = tl.where(ok, root, 0.0)
                root_sum = tl.sum(root_ok, 1)
                cond_m += share * ((rate - 0.5 * p) * dt + root_ok * (alpha0 * w + (alpha1 - alpha0) * w_mean[:, None]))
                spread = tl.where(ok, root - root_sum[:, None] / ASSETS, 0.0)
                cond_v += share * share * (cond0 * tl.sum(spread * spread, 1) + cond1 * root_sum * root_sum / ASSETS)
            if s % steps_per_date == steps_per_date - 1:
                sum_h += tl.exp(log_h).to(tl.float64)
                sum_b += tl.exp(log_b).to(tl.float64)
                sum_g += log_b
    tl.store(out_ptr + rows, tl.sum(tl.where(ok, sum_h, 0.0), 1), mask=row_ok)
    tl.store(out_ptr + paths + rows, tl.sum(tl.where(ok, sum_b, 0.0), 1), mask=row_ok)
    tl.store(out_ptr + 2 * paths + rows, tl.sum(tl.where(ok, sum_g, 0.0), 1), mask=row_ok)
    if EXTRA:
        tl.store(out_ptr + 3 * paths + rows, tl.sum(tl.where(ok, geo_h, 0.0), 1), mask=row_ok)
        tl.store(out_ptr + 4 * paths + rows, tl.sum(tl.where(ok, mix, 0.0), 1), mask=row_ok)
        tl.store(out_ptr + 5 * paths + rows, tl.sum(tl.where(ok, cond_m, 0.0), 1), mask=row_ok)
        tl.store(out_ptr + 6 * paths + rows, cond_v, mask=row_ok)
    if DIRS > 0:
        y_ok = row_ok[:, None] & (dirs[None, :] < DIRS)
        tl.store(y_ptr + rows[:, None] * DIRS + dirs[None, :], y, mask=y_ok)


def step_decay(case):
    t = torch.arange(case.steps + 1, dtype=torch.float64) * case.dt
    return (torch.exp(-case.kappa * t[:-1]) - torch.exp(-case.kappa * t[1:])) / case.kappa


def as_param(value, device):
    if torch.is_tensor(value):
        return value.to(device, torch.float32).contiguous(), 1
    return torch.full((1,), value, device=device, dtype=torch.float32), 0


def conditional_constants(case):
    n = case.assets
    g = case.spot_vol_corr
    side = 1 - g * g
    lam1, lam0 = 1 + (n - 1) * case.correlation, 1 - case.correlation
    return (g * lam0 / (g * g * lam0 + side), g * lam1 / (g * g * lam1 + side),
            lam0 * side / (g * g * lam0 + side), lam1 * side / (g * g * lam1 + side))


def launch(case, paths, device, asset=None, vol=None, seed=0, antithetic=False, write=False,
           directions=None, params=None, block=64, extra=False):
    assert case.steps % 2 == 0
    params = params or {}
    generate = asset is None
    if generate and write:
        asset = torch.empty(case.steps, paths, case.assets, device=device)
        vol = torch.empty_like(asset)
    if asset is None:
        asset = vol = torch.empty(1, device=device)
        step_stride = path_stride = 0
    else:
        assert asset.stride() == vol.stride() and asset.stride(2) == 1
        step_stride, path_stride = asset.stride(0), asset.stride(1)
    out = torch.empty(7 if extra else 3, paths, device=device, dtype=torch.float64)
    dirs = 0 if directions is None else directions.shape[0]
    if dirs:
        w = directions.to(device, torch.float32).contiguous()
        y = torch.empty(paths, dirs, device=device, dtype=torch.float32)
    else:
        w = y = torch.empty(1, device=device)
    v0, stride = as_param(params.get("v0", case.v0), device)
    theta, _ = as_param(params.get("theta", case.theta), device)
    rho, _ = as_param(params.get("rho", case.correlation), device)
    decay = step_decay(case).to(device, torch.float32)
    grid = (triton.cdiv(paths, block),)
    _paths[grid](asset, vol, step_stride, path_stride, seed, antithetic,
                 out, w, y, v0, theta, rho, stride, decay,
                 paths, case.steps, case.steps_per_date, case.dt, case.kappa, case.volvol,
                 case.spot_vol_corr, case.rate, case.dates, *conditional_constants(case),
                 EXTRA=extra, GENERATE=generate, WRITE=write, DIRS=dirs, DPAD=max(2, triton.next_power_of_2(max(dirs, 1))),
                 ASSETS=case.assets, PADDED=triton.next_power_of_2(case.assets), BLOCK=block)
    features = finish(case, out, params.get("strike", case.strike))
    if extra:
        features.update(finish_extra(case, out, params.get("strike", case.strike)))
    if dirs:
        features["projection"] = y
    if write:
        features["asset"], features["vol"] = asset, vol
    return features


def finish(case, out, strike):
    count = case.assets * case.dates
    discount = math.exp(-case.rate * case.expiry)
    arithmetic = case.spot * out[0] / count
    return {
        "payoff": discount * torch.relu(arithmetic - strike),
        "arithmetic": discount * arithmetic,
        "bs_arithmetic": discount * case.spot * out[1] / count,
        "geo_log": math.log(case.spot) + out[2].double() / count,
    }


def finish_extra(case, out, strike):
    count = case.assets * case.dates
    discount = math.exp(-case.rate * case.expiry)
    out = out.double()
    log_g = math.log(case.spot) + out[3] / count
    mean = math.log(case.spot) + out[5] / count
    variance = out[6].clamp(min=1e-20) / (count * count)
    sd = variance.sqrt()
    d1 = (mean - math.log(strike) + variance) / sd
    d2 = d1 - sd
    cdf = lambda x: 0.5 * torch.erfc(-x / math.sqrt(2))
    conditional = discount * (torch.exp(mean + 0.5 * variance) * cdf(d1) - strike * cdf(d2))
    return {"mix": (out[4] / count).float(), "cond_geo": (discount * torch.relu(torch.exp(log_g) - strike) - conditional).float()}


def features_from_normals(case, xi, **kwargs):
    n = case.assets
    return launch(case, xi.shape[1], xi.device, asset=xi[..., :n], vol=xi[..., n:], **kwargs)
