import math

import pytest
import torch

from heston.controls import control_set, evaluate, means
from heston.kernel import launch
from heston.measure import Method
from heston.model import (Case, arithmetic_mean, basket_features, correlate, geometric_call)
from heston.network import DirectionNet, brute_force_mean, default_panels, quadrature_mean
from heston.samplers import FullSobol, LeadingSobol

DEVICE = torch.device("cuda")
pytestmark = pytest.mark.skipif(not torch.cuda.is_available(), reason="needs a GPU")


def small_case(**changes):
    values = dict(name="test", assets=10, spot=100.0, strike=100.0, rate=0.05, expiry=1.0, dates=10,
                  steps_per_date=4, correlation=0.75, v0=0.06, theta=0.04, kappa=1.15, volvol=0.39,
                  spot_vol_corr=-0.64)
    values.update(changes)
    return Case(**values)


def sample_mean(values):
    v = values.double()
    return v.mean().item(), v.std().item() / math.sqrt(v.numel())


def many(case, paths, seed, **kwargs):
    parts = [launch(case, 1 << 18, DEVICE, seed=seed * 4096 + b, **kwargs) for b in range(paths >> 18)]
    return {k: torch.cat([p[k] for p in parts]) for k in parts[0]}


def test_kernel_matches_reference_simulation():
    case = small_case()
    out = launch(case, 4096, DEVICE, seed=11, write=True)
    ref = basket_features(case, correlate(out["asset"], case.correlation), out["vol"])
    for key in ref:
        assert torch.allclose(ref[key].double(), out[key].double(), rtol=1e-5, atol=1e-4)


def lag_correlation(x, dim):
    n = x.shape[dim]
    return (x.narrow(dim, 1, n - 1) * x.narrow(dim, 0, n - 1)).mean().item()


def test_kernel_normals_are_standard_independent_and_antithetic():
    case = small_case()
    paths = 1 << 16
    half = paths // 2
    out = launch(case, paths, DEVICE, seed=13, antithetic=True, write=True)
    assert torch.equal(out["asset"][:, half:], -out["asset"][:, :half])
    assert torch.equal(out["vol"][:, half:], -out["vol"][:, :half])
    a, v = out["asset"][:, :half].double(), out["vol"][:, :half].double()
    outputs = torch.stack([a[0::2], v[0::2], a[1::2], v[1::2]])
    flat = outputs.reshape(4, -1)
    se = 1 / math.sqrt(flat.shape[1])
    assert flat.mean(1).abs().max().item() < 5 * se
    assert (flat.var(1) - 1).abs().max().item() < 5 * math.sqrt(2) * se
    assert ((flat ** 4).mean(1) - 3).abs().max().item() < 5 * math.sqrt(96) * se
    assert (torch.corrcoef(flat) - torch.eye(4, device=DEVICE, dtype=flat.dtype)).abs().max().item() < 5 * se
    for k in range(4):
        for dim in range(3):
            assert abs(lag_correlation(outputs[k], dim)) < 5 * se


def test_seeds_far_apart_give_different_normals():
    case = small_case()
    a = launch(case, 1024, DEVICE, seed=5, write=True)["asset"]
    b = launch(case, 1024, DEVICE, seed=5 + (1 << 32), write=True)["asset"]
    assert (a - b).abs().max().item() > 1.0


@pytest.mark.parametrize("v0", [0.04, 0.09])
@pytest.mark.parametrize("strike", [90.0, 100.0, 110.0])
def test_geometric_closed_form_matches_its_monte_carlo(v0, strike):
    case = small_case(v0=v0, strike=strike)
    f = many(case, 1 << 22, 21)
    discount = math.exp(-case.rate * case.expiry)
    mean, se = sample_mean(discount * torch.relu(torch.exp(f["geo_log"]) - strike))
    assert abs(mean - geometric_call(case, strike)) < 4 * se


def test_arithmetic_controls_have_the_stated_mean():
    case = small_case()
    f = many(case, 1 << 22, 31)
    for key in ("arithmetic", "bs_arithmetic"):
        mean, se = sample_mean(f[key])
        assert abs(mean - arithmetic_mean(case)) < 4 * se


def test_every_classical_control_has_zero_mean():
    case = small_case()
    f = many(case, 1 << 22, 41)
    columns = control_set(case, "multi_fit1d")
    x = evaluate(columns, f).double() - means(columns, DEVICE)
    for j in range(x.shape[1]):
        mean, se = sample_mean(x[:, j])
        assert abs(mean) < 4.5 * se + 1e-12, columns[j][0]


def random_net(case, directions, extra=0):
    torch.manual_seed(100 + directions)
    net = DirectionNet(case.steps, 2 * case.assets, directions, 32, 2, extra).to(DEVICE)
    with torch.no_grad():
        net.directions.mul_(3.0)
        net.scale.fill_(5.0)
    return net


@pytest.mark.parametrize("directions", [1, 2, 3, 4])
def test_network_mean_matches_brute_force(directions):
    case = small_case()
    net = random_net(case, directions)
    panels = default_panels(directions)
    exact = quadrature_mean(net, panels)
    gen = torch.Generator(device=DEVICE)
    gen.manual_seed(7)
    brute, se = brute_force_mean(net, 1 << 25, gen)
    assert abs(exact - brute) < 4 * se
    assert abs(quadrature_mean(net, 2 * panels // 3) - exact) < 1e-2 * se


@pytest.mark.parametrize("directions", [1, 3])
def test_untrained_network_control_has_zero_mean_on_simulated_paths(directions):
    case = small_case()
    net = random_net(case, directions)
    mu = quadrature_mean(net, default_panels(directions))
    f = many(case, 1 << 22, 51, directions=net.directions.detach())
    with torch.no_grad():
        h = net.output(f["projection"])
    mean, se = sample_mean(h.double() - mu)
    assert abs(mean) < 4 * se


def test_kernel_projection_matches_einsum():
    case = small_case()
    net = random_net(case, 3)
    out = launch(case, 4096, DEVICE, seed=3, write=True, directions=net.directions.detach())
    xi = torch.cat([out["asset"], out["vol"]], -1)
    with torch.no_grad():
        assert torch.allclose(net.project(xi), out["projection"], rtol=1e-4, atol=1e-3)


@pytest.mark.parametrize("spec", [
    {"sampler": "plain", "controls": "none"},
    {"sampler": "antithetic", "controls": "geo"},
    {"sampler": "rqmc_lead", "lead": 16, "paths": 16384, "controls": "multi"},
    {"sampler": "rqmc_full", "paths": 16384, "controls": "fit1d"},
])
def test_every_sampler_gives_the_same_price(spec):
    case = small_case()
    reference = Method(case, {"sampler": "antithetic", "controls": "multi_fit1d"}, DEVICE, 1)
    reference.fit(1 << 18, 2)
    ref = torch.tensor([reference.price(1000 + r) for r in range(64)], dtype=torch.float64)
    method = Method(case, spec, DEVICE, 3)
    method.fit(1 << 18, 4)
    values = torch.tensor([method.price(2000 + r) for r in range(64)], dtype=torch.float64)
    se = math.sqrt(values.var().item() / 64 + ref.var().item() / 64)
    assert abs(values.mean().item() - ref.mean().item()) < 4 * se


def test_sobol_samplers_give_standard_normals():
    case = small_case()
    gen = torch.Generator(device=DEVICE)
    gen.manual_seed(9)
    for sampler in (LeadingSobol(case, 32, 1 << 14, 5, DEVICE), FullSobol(case, 1 << 14, 5, DEVICE)):
        xi = sampler.batch(0, 1 << 14, sampler.shift(gen), gen)
        assert abs(xi.mean().item()) < 0.01
        assert abs(xi.std().item() - 1) < 0.01
        flat = xi.permute(1, 0, 2).reshape(xi.shape[1], -1)
        cov = flat.T @ flat / flat.shape[0]
        off = cov - torch.diag(torch.diagonal(cov))
        assert off.abs().max().item() < 0.08
