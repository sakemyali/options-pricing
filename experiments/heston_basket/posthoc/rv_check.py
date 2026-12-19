import json
import math

import torch

from rv_run import CONFIG, RAW
from heston.kernel import launch as author_launch
from heston.model import Case, case_from_config, geometric_moments
from rv.basis import Basis, phd_vectors, review_directions
from rv.kernel_x import launch
from rv.methods import ReviewMethod
from screen import extras

DEVICE = torch.device("cuda")


def small_case(**changes):
    values = dict(name="test", assets=10, spot=100.0, strike=100.0, rate=0.05, expiry=1.0, dates=10,
                  steps_per_date=4, correlation=0.75, v0=0.06, theta=0.04, kappa=1.15, volvol=0.39,
                  spot_vol_corr=-0.64)
    values.update(changes)
    return Case(**values)


def check_kernel_matches(case):
    dirs = torch.randn(3, case.steps, 2 * case.assets, device=DEVICE) * 0.05
    a = author_launch(case, 4096, DEVICE, seed=17, write=True, directions=dirs)
    b = launch(case, 4096, DEVICE, seed=17, write=True, directions=dirs, extra=True)
    for key in ("payoff", "arithmetic", "bs_arithmetic", "geo_log", "projection"):
        print(key, "max abs diff vs author kernel", (a[key] - b[key]).abs().max().item())
        assert torch.allclose(a[key].double(), b[key].double(), rtol=1e-4, atol=1e-3), key
    xi = torch.cat([b["asset"], b["vol"]], -1)
    ref = extras(case, xi)
    count = case.assets * case.dates
    mix_ref = ref["dmix"]
    err_mix = (b["mix"].double() - mix_ref).abs().max().item()
    err_cond = (b["cond_geo"].double() - ref["cond_geo"]).abs().max().item()
    print("kernel extras vs torch reference: max error mix", err_mix, "cond_geo", err_cond, "scale", ref["cond_geo"].abs().max().item())
    assert err_mix < 1e-4 and err_cond < 1e-3


def check_zero_means(case, paths=1 << 23):
    vectors, _ = phd_vectors(case, "multi_fit1d", 3, 1 << 16, 5, DEVICE)
    directions = review_directions(case, True, vectors).float().to(DEVICE)
    basis = Basis(directions.shape[0], 3, DEVICE)
    total = None
    square = None
    for b in range(paths >> 18):
        f = launch(case, 1 << 18, DEVICE, seed=99 * 4096 + b, directions=directions, extra=True)
        m, s = geometric_moments(case)
        cols = torch.cat([basis.columns(((f["geo_log"] - m) / s), f["projection"]).double(),
                          f["mix"].double().unsqueeze(1), f["cond_geo"].double().unsqueeze(1)], 1)
        total = cols.sum(0) if total is None else total + cols.sum(0)
        square = (cols * cols).sum(0) if square is None else square + (cols * cols).sum(0)
    mean = total / paths
    se = ((square / paths - mean * mean) / paths).sqrt()
    z = (mean / se)
    print(f"{case.name}: {z.numel()} new controls, max |z| of mean {z.abs().max().item():.2f}, count |z|>3: {(z.abs() > 3).sum().item()}, mean z^2 {(z * z).mean().item():.3f}")
    print("mix z", z[-2].item(), "cond_geo z", z[-1].item())


def check_price(name):
    case = case_from_config(name, CONFIG["cases"][name])
    ref = json.loads((RAW / f"{name}_reference.json").read_text())
    vectors, _ = phd_vectors(case, "multi_fit1d", 3, 1 << 18, 7, DEVICE)
    directions = review_directions(case, True, vectors)
    method = ReviewMethod(case, {"sampler": "antithetic", "controls": "multi_fit1d", "extra": True}, DEVICE, directions)
    method.fit(1 << 18, 8)
    values = torch.tensor([method.price(123456 + r) for r in range(1000)], dtype=torch.float64)
    se = math.sqrt(values.var().item() / values.numel() + ref["se"] ** 2)
    print(f"{name}: price {values.mean().item():.6f} reference {ref['price']:.6f} z {(values.mean().item() - ref['price']) / se:.2f}")


if __name__ == "__main__":
    torch.backends.cuda.matmul.allow_tf32 = False
    check_kernel_matches(small_case())
    check_kernel_matches(case_from_config("B", CONFIG["cases"]["B"]))
    check_kernel_matches(case_from_config("A", CONFIG["cases"]["A"]))
    check_zero_means(small_case())
    check_zero_means(small_case(v0=0.09, strike=110.0))
    check_zero_means(small_case(volvol=0.01, kappa=2.0, spot_vol_corr=-0.2, v0=0.04))
    check_price("B")
    check_price("A")
