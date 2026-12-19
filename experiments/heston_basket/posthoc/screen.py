import json
import math
import sys

import torch

from rv_run import CONFIG, MODELS, RAW
from heston.controls import control_set, evaluate, means
from heston.kernel import features_from_normals
from heston.model import case_from_config, correlate, date_index, geometric_moments, mean_variance_per_step
from heston.network import DirectionNet, default_panels, quadrature_mean

DEVICE = torch.device("cuda")


def dates_after(case):
    idx = date_index(case)
    return torch.tensor([sum(1 for i in idx if i >= k) for k in range(case.steps)], dtype=torch.float64)


def variance_weights(case):
    nk = dates_after(case) / case.dates
    q = nk ** 2
    decay = 1 - case.kappa * case.dt
    gam = torch.zeros(case.steps, dtype=torch.float64)
    for j in range(case.steps):
        k = torch.arange(j + 1, case.steps)
        gam[j] = (q[k] * case.dt * decay ** (k - 1 - j)).sum()
    return gam


def gaussian_directions(case):
    n, s = case.assets, case.steps
    a = (1 - case.correlation) ** 0.5
    c = (1 + (n - 1) * case.correlation) ** 0.5
    g = case.spot_vol_corr
    side = (1 - g * g) ** 0.5
    vbar = mean_variance_per_step(case)
    root = (vbar * case.dt).sqrt()
    nk = dates_after(case)
    geo = torch.zeros(s, 2 * n, dtype=torch.float64)
    geo[:, :n] = (nk / (n * case.dates) * root * c).view(-1, 1)
    var = torch.zeros(s, 2 * n, dtype=torch.float64)
    weight = variance_weights(case) * case.volvol * root / n
    var[:, :n] = (weight * g * c).view(-1, 1)
    var[:, n:] = (weight * side).view(-1, 1)
    return geo, var


def extras(case, xi):
    n, dt = case.assets, case.dt
    g = case.spot_vol_corr
    side = (1 - g * g) ** 0.5
    rho = case.correlation
    lam1, lam0 = 1 + (n - 1) * rho, 1 - rho
    al1, al0 = g * lam1 / (g * g * lam1 + side ** 2), g * lam0 / (g * g * lam0 + side ** 2)
    c1, c0 = lam1 * side ** 2 / (g * g * lam1 + side ** 2), lam0 * side ** 2 / (g * g * lam0 + side ** 2)
    xa, xv = xi[..., :n].double(), xi[..., n:].double()
    A = correlate(xa, rho)
    w = g * A + side * xv
    vbar = mean_variance_per_step(case).to(xi.device)
    nk = dates_after(case).to(xi.device) / (n * case.dates)
    gam = variance_weights(case).to(xi.device)
    m = xi.shape[1]
    v = torch.full((m, n), case.v0, dtype=torch.float64, device=xi.device)
    mq = torch.zeros(m, dtype=torch.float64, device=xi.device)
    mq_lin = torch.zeros_like(mq)
    xh = torch.zeros_like(mq)
    dmix = torch.zeros_like(mq)
    drift = torch.zeros_like(mq)
    cmean = torch.zeros_like(mq)
    cvar = torch.zeros_like(mq)
    log_s = torch.zeros(m, n, dtype=torch.float64, device=xi.device)
    cond_log = torch.zeros(m, n, dtype=torch.float64, device=xi.device)
    idx = set(date_index(case))
    arith_cond = torch.zeros_like(mq)
    per_date = []
    for k in range(case.steps):
        p = v.clamp(min=0)
        root = (p * dt).sqrt()
        eps = case.volvol * root * w[k]
        mq += gam[k] * eps.mean(1)
        mq_lin += gam[k] * case.volvol * (vbar[k] * dt).sqrt() * w[k].mean(1)
        xh += nk[k] * (root * A[k]).sum(1)
        dmix += nk[k] * ((root - (vbar[k] * dt).sqrt()) * A[k]).sum(1)
        drift += nk[k] * ((case.rate - 0.5 * p) * dt).sum(1)
        ew = al0 * w[k] + (al1 - al0) * w[k].mean(1, keepdim=True)
        b = nk[k] * root
        cmean += (b * ew).sum(1)
        sb = b.sum(1)
        cvar += c0 * ((b * b).sum(1) - sb * sb / n) + c1 * sb * sb / n
        log_s += (case.rate - 0.5 * p) * dt + root * A[k]
        cii = c0 + (c1 - c0) / n
        cond_log += (case.rate - 0.5 * p) * dt + root * ew + 0.5 * root * root * cii
        if k in idx:
            arith_cond += (torch.exp(log_s) - torch.exp(cond_log)).mean(1)
            per_date.append(torch.exp(log_s).mean(1))
        v = v + case.kappa * (case.theta - p) * dt + eps
    disc = math.exp(-case.rate * case.expiry)
    log_g = math.log(case.spot) + drift + xh
    mean_g = math.log(case.spot) + drift + cmean
    sd = cvar.clamp(min=1e-30).sqrt()
    k = case.strike
    d1 = (mean_g - math.log(k) + cvar) / sd
    d2 = d1 - sd
    ncdf = lambda x: 0.5 * torch.erfc(-x / math.sqrt(2))
    cond_call = disc * (torch.exp(mean_g + 0.5 * cvar) * ncdf(d1) - k * ncdf(d2))
    heston_geo_call = disc * torch.relu(torch.exp(log_g) - k)
    out = {
        "mq": mq, "mq_lin": mq_lin, "xh": xh, "dmix": dmix,
        "cond_geo": heston_geo_call - cond_call,
        "arith_cond": disc * case.spot * arith_cond / case.dates,
    }
    times = [(i + 1) * dt for i in date_index(case)]
    for j, t in enumerate(times):
        out[f"date_{j}"] = disc * case.spot * (per_date[j] - math.exp(case.rate * t))
    return out


def project(xi, direction):
    return torch.einsum("smk,sk->m", xi.double(), direction.to(xi.device))


def hinge_mean(q):
    return math.exp(-0.5 * q * q) / math.sqrt(2 * math.pi) - q * 0.5 * math.erfc(q / math.sqrt(2))


def tensor_basis(e1, e2, knots1, knots2):
    b1 = [e1] + [torch.relu(e1 - q) - hinge_mean(q) for q in knots1]
    b2 = [e2, e2 * e2 - 1] + [torch.relu(e2 - q) - hinge_mean(q) for q in knots2]
    cols = list(b2)
    for f in [e1] + [torch.relu(e1 - q) for q in knots1]:
        for h in b2:
            cols.append(f * h)
    return cols


def hermite(x, k):
    h0, h1 = torch.ones_like(x), x
    if k == 0:
        return h0
    for j in range(1, k):
        h0, h1 = h1, x * h1 - j * h0
    return h1


def hermite_basis(ys, degree):
    import itertools
    cols = []
    d = len(ys)
    for powers in itertools.product(range(degree + 1), repeat=d):
        if 0 < sum(powers) <= degree:
            col = torch.ones_like(ys[0])
            for y, k in zip(ys, powers):
                if k:
                    col = col * hermite(y, k)
            cols.append(col)
    return torch.stack(cols, 1)


def average_normals(case, z):
    n = case.assets
    return torch.cat([z[..., :n].sum(-1), z[..., n:].sum(-1)], 0).T.double() / math.sqrt(n)


def phd_directions(case, paths, seed, net, net_mean, chunk=32768):
    gen = torch.Generator(device=DEVICE)
    gen.manual_seed(seed)
    base_cols = control_set(case, "multi_fit1d")
    mu = means(base_cols, DEVICE)
    store = []
    for start in range(0, paths, chunk):
        xi = torch.randn(case.steps, chunk, 2 * case.assets, generator=gen, device=DEVICE)
        pay, ctrl = [], []
        for sign in (1.0, -1.0):
            f = features_from_normals(case, sign * xi)
            pay.append(f["payoff"].double())
            ctrl.append(evaluate(base_cols, f).double() - mu)
        store.append((average_normals(case, xi).float(), 0.5 * (pay[0] + pay[1]), 0.5 * (ctrl[0] + ctrl[1])))
    y = torch.cat([s[1] for s in store])
    x = torch.cat([s[2] for s in store])
    design = torch.cat([torch.ones_like(y).unsqueeze(1), x], 1)
    beta = torch.linalg.lstsq(design, y.unsqueeze(1)).solution.squeeze(1)
    dim = 2 * case.steps
    h = torch.zeros(dim, dim, dtype=torch.float64, device=DEVICE)
    mean_r = 0.0
    for u, p, c in store:
        r = p - beta[0] - c @ beta[1:]
        u = u.double()
        h += (r.unsqueeze(1) * u).T @ u
        mean_r += r.sum().item()
    h = h / paths - (mean_r / paths) * torch.eye(dim, dtype=torch.float64, device=DEVICE)
    values, vectors = torch.linalg.eigh(h)
    order = torch.argsort(values.abs(), descending=True)
    print("pHd top eigenvalues", [round(v, 4) for v in values[order[:10]].tolist()])
    return vectors[:, order]


def phd_projection(case, z, vectors, k):
    u = average_normals(case, z)
    return [u @ vectors[:, j] for j in range(k)]


def load_net(case, name, spec):
    net = DirectionNet(case.steps, 2 * case.assets, spec["directions"], spec["width"], spec["depth"]).to(DEVICE)
    net.load_state_dict(torch.load(MODELS / f"{name}.pt", map_location=DEVICE))
    net.eval()
    return net


def to_average(case, direction):
    n = case.assets
    return torch.cat([direction[:, :n].sum(1), direction[:, n:].sum(1)]) / math.sqrt(n)


def sample(case, paths, seed, net, net_mean, basis, netbasis, chunk=32768):
    gen = torch.Generator(device=DEVICE)
    gen.manual_seed(seed)
    base_cols = control_set(case, "multi_fit1d")
    mu = means(base_cols, DEVICE)
    cov = net.directions.detach().double().flatten(1)
    white = torch.linalg.cholesky(cov @ cov.T)
    rows = {}
    for start in range(0, paths, chunk):
        xi = torch.randn(case.steps, chunk, 2 * case.assets, generator=gen, device=DEVICE)
        pair = []
        for sign in (1.0, -1.0):
            z = sign * xi
            f = features_from_normals(case, z)
            row = {"payoff": f["payoff"].double(), "base": evaluate(base_cols, f).double() - mu}
            with torch.no_grad():
                row["net"] = net(z).double() - net_mean
                yn = net.project(z).double()
            row["yw"] = torch.linalg.solve_triangular(white, yn.T, upper=False).T
            row.update(extras(case, z))
            row["proj"] = average_normals(case, z) @ basis
            row["netdirs"] = average_normals(case, z) @ netbasis
            pair.append(row)
        for key in pair[0]:
            rows.setdefault(key, []).append(0.5 * (pair[0][key] + pair[1][key]))
            rows.setdefault(key + "@single", []).append(pair[0][key])
            rows.setdefault(key + "@minus", []).append(pair[1][key])
    return {k: torch.cat(v) for k, v in rows.items()}


def hinge_hermite(e1, others, knots, degree_other, cross_degree):
    cols = [hermite_basis(others, degree_other)] if others else []
    for y in others:
        for a in range(1, cross_degree + 1):
            h = hermite(y, a)
            cols.append((e1 * h).unsqueeze(1))
            cols.append(torch.stack([torch.relu(e1 - q) * h for q in knots], 1))
    if len(others) >= 2:
        for i in range(len(others)):
            for j in range(i + 1, len(others)):
                h = others[i] * others[j]
                cols.append((e1 * h).unsqueeze(1))
                cols.append(torch.stack([torch.relu(e1 - q) * h for q in knots], 1))
    return torch.cat(cols, 1)


def bases(data, suffix, knots):
    proj = data["proj" + suffix]
    e1 = proj[:, 0]
    yw = data["yw" + suffix]
    out = {}
    out["hp_herm6"] = hermite_basis([proj[:, 0], proj[:, 1]], 6)
    out["hp_hinge"] = hinge_hermite(e1, [proj[:, 1]], knots, 4, 2)
    for k in (1, 2, 3, 5):
        others = [proj[:, 2 + j] for j in range(k)]
        out[f"phd{k}_hinge"] = hinge_hermite(e1, others, knots, 4, 2)
        out[f"hp+phd{k}_hinge"] = hinge_hermite(e1, [proj[:, 1]] + others, knots, 4 if k < 3 else 3, 2)
    out["net_herm4"] = hermite_basis([yw[:, j] for j in range(yw.shape[1])], 4)
    nd = data["netdirs" + suffix]
    out["netdirs_hinge"] = hinge_hermite(e1, [nd[:, j] for j in range(nd.shape[1])], knots, 3, 2)
    out["hp+netdirs_hinge"] = hinge_hermite(e1, [proj[:, 1]] + [nd[:, j] for j in range(nd.shape[1])], knots, 3, 2)
    return out


def design(data, names, suffix=""):
    cols = []
    for name in names:
        x = data[name + suffix]
        cols.append(x if x.dim() == 2 else x.unsqueeze(1))
    return torch.cat(cols, 1)


def residual_variance(train, test, cols_train, cols_test, suffix=""):
    y = train["payoff" + suffix]
    keep = cols_train.var(0) > 1e-9 * (cols_train.abs().max(0).values ** 2 + 1e-30)
    cols_train, cols_test = cols_train[:, keep], cols_test[:, keep]
    x = torch.cat([torch.ones_like(y).unsqueeze(1), cols_train], 1)
    gram = x.T @ x
    gram += 1e-10 * torch.trace(gram) / gram.shape[0] * torch.eye(gram.shape[0], device=gram.device, dtype=gram.dtype)
    beta = torch.linalg.solve(gram, x.T @ y)
    yt = test["payoff" + suffix]
    r = yt - cols_test @ beta[1:]
    return r.var().item(), r.mean().item(), r.std().item() / math.sqrt(r.numel())


def main(name, paths):
    case = case_from_config(name, CONFIG["cases"][name])
    info = next(i for i in json.loads((RAW / f"{name}_networks.json").read_text())
                if i["name"] == ("residual_d4_w64x2"))
    net = load_net(case, f"{name}_residual_d4_w64x2", info["spec"])
    geo_dir, var_dir = gaussian_directions(case)
    geo = to_average(case, geo_dir)
    var = to_average(case, var_dir)
    phd = phd_directions(case, 1 << 20, 13, net, info["mean"])[:, :8].double()
    basis = torch.cat([geo.view(-1, 1), var.view(-1, 1), phd.cpu()], 1)
    q, _ = torch.linalg.qr(basis)
    q = q * torch.sign((q * basis).sum(0))
    print("cosine of var dir with geo", float((geo @ var) / geo.norm() / var.norm()))
    print("pHd cosines with geo", [round(float(x), 3) for x in (phd.cpu().T @ geo / geo.norm())])
    print("pHd cosines with var", [round(float(x), 3) for x in (phd.cpu().T @ var / var.norm())])
    basis = q.to(DEVICE)
    u_net = net.directions.detach().double().cpu()
    avg = torch.cat([u_net[..., :case.assets].sum(-1), u_net[..., case.assets:].sum(-1)], 1).T / math.sqrt(case.assets)
    nb = torch.cat([geo.view(-1, 1), avg], 1)
    qn, _ = torch.linalg.qr(nb)
    netbasis = qn[:, 1:].to(DEVICE)
    train = sample(case, paths, 11, net, info["mean"], basis, netbasis)
    test = sample(case, paths, 12, net, info["mean"], basis, netbasis)
    knots = [-2.0 + 0.5 * j for j in range(9)]
    for data in (train, test):
        for sfx in ("", "@single"):
            if sfx == "":
                plus = bases(data, "@single", knots)
                minus = bases(data, "@minus", knots)
                for k in plus:
                    data[k] = 0.5 * (plus[k] + minus[k])
            else:
                for k, v in bases(data, sfx, knots).items():
                    data[k + sfx] = v
    extra_names = ["mq", "dmix", "cond_geo", "arith_cond"] + [f"date_{j}" for j in range(case.dates)]
    sets = {"base": ["base"], "base+net": ["base", "net"], "base+extras": ["base"] + extra_names}
    for k in bases(train, "@single", knots):
        sets[f"base+{k}"] = ["base", k]
    for k in ("phd3_hinge", "hp+phd3_hinge", "hp+phd5_hinge"):
        sets[f"base+{k}+extras"] = ["base", k] + extra_names
    sets["base+hp+phd3_hinge+extras+net"] = ["base", "hp+phd3_hinge", "net"] + extra_names
    for drop in ["mq", "dmix", "cond_geo", "arith_cond", "dates"]:
        names = [e for e in extra_names if not (e == drop or (drop == "dates" and e.startswith("date_")))]
        sets[f"base+hp+phd3_hinge+extras-{drop}"] = ["base", "hp+phd3_hinge"] + names
    for only in ["mq", "dmix", "cond_geo", "arith_cond"]:
        sets[f"base+hp+phd3_hinge+{only}"] = ["base", "hp+phd3_hinge", only]
    sets["base+hp+phd3_hinge+dates"] = ["base", "hp+phd3_hinge"] + [f"date_{j}" for j in range(case.dates)]
    plain = test["payoff@single"].var().item()
    print(f"{name}: plain per-path variance {plain:.5g}")
    for label, names in sets.items():
        anti = residual_variance(train, test, design(train, names), design(test, names))
        single = residual_variance(train, test, design(train, names, "@single"), design(test, names, "@single"), "@single")
        cols = design(train, names).shape[1]
        print(f"{label:36s} cols {cols:4d} antithetic pair var {anti[0]:.5g} mean {anti[1]:.6f}+-{anti[2]:.1e} | single var {single[0]:.5g} mean {single[1]:.5f}+-{single[2]:.1e}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
