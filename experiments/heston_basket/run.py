import argparse
import json
import math
import pathlib
import time

import numpy as np
import torch

from heston.controls import control_set, evaluate, fit_beta, means
from heston.kernel import launch
from heston.measure import (Method, bootstrap_ratio, gpu_others, gpu_utilization, replicate,
                            summary, tune)
from heston.model import case_from_config
from heston.network import (DirectionNet, brute_force_mean, count_parameters, default_panels,
                            quadrature_mean, train)

ROOT = pathlib.Path(__file__).resolve().parent
RESULTS = ROOT.parent.parent / "results" / "heston"
RAW = RESULTS / "raw"
MODELS = ROOT / "out" / "models"
DEVICE = torch.device("cuda")


def load(name):
    return json.loads((ROOT / name).read_text())


CONFIG = load("config.json")
GRID = load("grid.json")
SEEDS = CONFIG["seeds"]
RULE = CONFIG["rule"]


def case_named(name):
    return case_from_config(name, CONFIG["cases"][name])


def save(name, data):
    RAW.mkdir(parents=True, exist_ok=True)
    (RAW / name).write_text(json.dumps(data, indent=1))


def read(name):
    return json.loads((RAW / name).read_text())


def seed_block(kind, index):
    return SEEDS[kind] + index * SEEDS["per_method"]


def label(spec):
    parts = [spec["sampler"]]
    if "lead" in spec:
        parts.append(f"lead{spec['lead']}")
    if "paths" in spec:
        parts.append(f"m{spec['paths']}")
    parts.append(spec.get("controls", "none"))
    if spec.get("network"):
        parts.append(spec["network"])
    return "/".join(parts)


def classical_specs():
    out = []
    for sampler in GRID["classical"]["samplers"]:
        for controls in GRID["classical"]["controls"]:
            out.append(dict(sampler, controls=controls))
    return out


def network_name(net, target):
    return f"{target}_d{net['directions']}_w{net['width']}x{net['depth']}"


def check_gpu():
    others = gpu_others()
    return {"other_gpu_processes": others, "utilization_before": gpu_utilization()}


def measure(case, spec, index, kind, count, net=None, net_mean=None, net_extra=None, extra_setup=0.0):
    method = Method(case, spec, DEVICE, seed_block("sobol_table", index), net, net_mean, net_extra)
    method.fit(RULE["pilot_paths"], seed_block("pilot", index))
    tuning = tune(method, seed_block("tuning", index))
    state = check_gpu()
    values, seconds = replicate(method, seed_block(kind, index), count)
    return {
        "label": label(spec), "spec": spec, "index": index, "seeds": kind,
        "tuning": tuning, "gpu": state,
        "setup_seconds": method.setup_seconds() + extra_setup,
        "values": values, "seconds": seconds,
        "summary": summary(values, seconds),
    }


def stage_classical(name):
    case = case_named(name)
    rows = []
    for index, spec in enumerate(classical_specs()):
        row = measure(case, spec, index, "selection", RULE["selection_replications"])
        print(name, row["label"], f"{row['summary']['efficiency']:.4g}", flush=True)
        rows.append(row)
    save(f"{name}_classical.json", rows)


def best(rows):
    return max(rows, key=lambda r: r["summary"]["efficiency"])


def residual_controls(name):
    rows = read(f"{name}_classical.json")
    controls = best(rows)["spec"]["controls"]
    return "multi" if controls == "none" else controls


def residual_target(case, controls, seed):
    columns = control_set(case, controls)
    mu = means(columns, DEVICE)
    torch.cuda.synchronize()
    start = time.perf_counter()
    f = launch(case, RULE["pilot_paths"], DEVICE, seed=seed * 4096)
    beta = fit_beta(f["payoff"], evaluate(columns, f), mu)
    torch.cuda.synchronize()
    seconds = time.perf_counter() - start

    def target(features, params):
        return features["payoff"] - ((evaluate(columns, features).double() - mu) @ beta).float()
    return target, seconds


def payoff_target(features, params):
    return features["payoff"]


def build_net(case, spec, extra=0):
    return DirectionNet(case.steps, 2 * case.assets, spec["directions"], spec["width"], spec["depth"], extra).to(DEVICE)


def net_mean(net, extra=None):
    torch.cuda.synchronize()
    start = time.perf_counter()
    panels = default_panels(net.directions.shape[0])
    value = quadrature_mean(net, panels, extra)
    torch.cuda.synchronize()
    seconds = time.perf_counter() - start
    coarser = quadrature_mean(net, 2 * panels // 3, extra)
    return value, abs(coarser - value), seconds


def train_one(case, spec, target_name, controls, index):
    torch.manual_seed(seed_block("training", index))
    net = build_net(case, spec)
    extra_seconds = 0.0
    if target_name == "residual":
        target, extra_seconds = residual_target(case, controls, seed_block("pilot", 5000 + index))
    else:
        target = payoff_target
    training = GRID["training"]
    seconds, history = train(net, case, target, training["steps"], training["batch"],
                             seed_block("training", index), training["lr"])
    mean, error, q_seconds = net_mean(net)
    gen = torch.Generator(device=DEVICE)
    gen.manual_seed(seed_block("brute_force", index))
    brute, brute_se = brute_force_mean(net, 1 << 24, gen)
    info = {
        "name": network_name(spec, target_name), "spec": spec, "target": target_name,
        "residual_of": controls if target_name == "residual" else None,
        "parameters": count_parameters(net),
        "head_parameters": sum(p.numel() for p in net.head.parameters()),
        "train_seconds": seconds, "target_pilot_seconds": extra_seconds,
        "quadrature_seconds": q_seconds, "mean": mean, "quadrature_change": error,
        "brute_force_mean": brute, "brute_force_se": brute_se, "history": history,
    }
    return net, info


def stage_train(name):
    case = case_named(name)
    controls = residual_controls(name)
    infos = []
    MODELS.mkdir(parents=True, exist_ok=True)
    for t_index, target_name in enumerate(GRID["targets"]):
        for n_index, spec in enumerate(GRID["networks"]):
            index = t_index * len(GRID["networks"]) + n_index
            net, info = train_one(case, spec, target_name, controls, index)
            torch.save(net.state_dict(), MODELS / f"{name}_{info['name']}.pt")
            print(name, info["name"], info["parameters"], f"{info['train_seconds']:.1f}s", info["history"][-1],
                  f"mean {info['mean']:.6f} change {info['quadrature_change']:.2e} brute {info['brute_force_mean']:.6f}+-{info['brute_force_se']:.1e}", flush=True)
            infos.append(info)
    save(f"{name}_networks.json", infos)


def load_net(case, name, info, extra=0):
    net = build_net(case, info["spec"], extra)
    net.load_state_dict(torch.load(MODELS / f"{name}_{info['name']}.pt", map_location=DEVICE))
    net.eval()
    return net


def network_specs(name):
    infos = read(f"{name}_networks.json")
    out = []
    for info in infos:
        for sampler in GRID["network_samplers"]:
            controls = info["residual_of"] if info["target"] == "residual" else "none"
            out.append((dict(sampler, controls=controls, network=info["name"]), info))
    return out


def network_setup(info):
    return info["train_seconds"] + info["target_pilot_seconds"] + info["quadrature_seconds"]


def stage_network(name):
    case = case_named(name)
    rows = []
    offset = len(classical_specs())
    for i, (spec, info) in enumerate(network_specs(name)):
        net = load_net(case, name, info)
        row = measure(case, spec, offset + i, "selection", RULE["selection_replications"],
                      net=net, net_mean=info["mean"], extra_setup=network_setup(info))
        row["parameters"] = info["parameters"]
        print(name, row["label"], f"{row['summary']['efficiency']:.4g}", flush=True)
        rows.append(row)
    save(f"{name}_network.json", rows)


def find_info(name, key):
    return next(i for i in read(f"{name}_networks.json") if i["name"] == key)


def rebuild(case, name, row, kind, count, index):
    spec = row["spec"]
    if spec.get("network"):
        info = find_info(name, spec["network"])
        if kind == "rerun":
            net, info = train_one(case, info["spec"], info["target"], info["residual_of"], 500 + index)
            out = measure(case, spec, index, kind, count, net=net, net_mean=info["mean"], extra_setup=network_setup(info))
            out["retrained"] = info
            return out
        net = load_net(case, name, info)
        return measure(case, spec, index, kind, count, net=net, net_mean=info["mean"], extra_setup=network_setup(info))
    return measure(case, spec, index, kind, count)


def compare(top, bottom):
    target = RULE["target_standard_error"]
    seed = SEEDS["bootstrap"]
    a = (top["values"], top["seconds"])
    b = (bottom["values"], bottom["seconds"])
    low, high = bootstrap_ratio(a, b, RULE["bootstrap_resamples"], seed)
    t_top = top["summary"]["variance"] * top["summary"]["seconds"] / target ** 2
    t_bottom = bottom["summary"]["variance"] * bottom["summary"]["seconds"] / target ** 2
    low_t, high_t = bootstrap_ratio(a, b, RULE["bootstrap_resamples"], seed + 1,
                                    top["setup_seconds"], bottom["setup_seconds"], target)
    gain = t_bottom - t_top
    extra = top["setup_seconds"] - bottom["setup_seconds"]
    payback = math.ceil(extra / gain) if gain > 0 and extra > 0 else (0 if gain > 0 else None)
    return {
        "ratio": top["summary"]["efficiency"] / bottom["summary"]["efficiency"],
        "ratio_interval": [low, high],
        "wins": low > 1,
        "seconds_at_target": {"network": t_top, "classical": t_bottom},
        "setup_seconds": {"network": top["setup_seconds"], "classical": bottom["setup_seconds"]},
        "ratio_with_training": (t_bottom + bottom["setup_seconds"]) / (t_top + top["setup_seconds"]),
        "ratio_with_training_interval": [low_t, high_t],
        "wins_with_training": low_t > 1,
        "payback_pricings": payback,
    }


def stage_final(name, kind="final"):
    case = case_named(name)
    classical = best(read(f"{name}_classical.json"))
    network = best(read(f"{name}_network.json"))
    index_c = classical["index"] + (500 if kind == "rerun" else 0)
    index_n = network["index"] + (500 if kind == "rerun" else 0)
    count = RULE["final_replications"]
    rows = {"classical": rebuild(case, name, classical, kind, count, index_c),
            "network": rebuild(case, name, network, kind, count, index_n)}
    rows["comparison"] = compare(rows["network"], rows["classical"])
    print(name, kind, json.dumps(rows["comparison"]), flush=True)
    save(f"{name}_{kind}.json", rows)


def stage_reference(name):
    case = case_named(name)
    spec = {"sampler": "antithetic", "controls": "multi_fit1d"}
    method = Method(case, spec, DEVICE, seed_block("sobol_table", 9999))
    method.fit(RULE["pilot_paths"], seed_block("pilot", 9999))
    values = [method.price(seed_block("reference", 0) + r) for r in range(1024)]
    v = np.asarray(values)
    out = {"spec": spec, "pricings": len(v), "paths": method.paths * len(v),
           "price": float(v.mean()), "se": float(v.std(ddof=1) / math.sqrt(len(v)))}
    print(name, "reference", out, flush=True)
    save(f"{name}_reference.json", out)


def normalise(point, ranges):
    return torch.tensor([[2 * (point[k] - lo) / (hi - lo) - 1 for k, (lo, hi) in ranges.items()]])


def point_case(case, point):
    v = point["vol"] ** 2
    return case.with_values(strike=point["strike"], v0=v, theta=v, correlation=point["correlation"])


def sampler_for(ranges):
    def sample(batch, gen):
        u = torch.rand(batch, len(ranges), generator=gen, device=gen.device)
        values = {k: lo + (hi - lo) * u[:, i] for i, (k, (lo, hi)) in enumerate(ranges.items())}
        variance = values["vol"] ** 2
        params = {"strike": values["strike"], "v0": variance, "theta": variance, "rho": values["correlation"]}
        return params, 2 * u - 1
    return sample


def stage_multi():
    spec_multi = GRID["multi"]
    name = spec_multi["case"]
    base = case_named(name)
    ranges = spec_multi["ranges"]
    best_net = best(read(f"{name}_network.json"))
    arch = find_info(name, best_net["spec"]["network"])["spec"]
    sampler = dict((k, v) for k, v in best_net["spec"].items() if k in ("sampler", "lead", "paths"))
    controls = best(read(f"{name}_classical.json"))["spec"]["controls"]
    training = GRID["training"]
    torch.manual_seed(seed_block("training", 100))
    shared = build_net(base, arch, extra=len(ranges))
    shared_seconds, shared_history = train(shared, base, payoff_target, training["steps"] * spec_multi["steps_factor"],
                                           training["batch"], seed_block("training", 100), training["lr"],
                                           sample_params=sampler_for(ranges))
    torch.save(shared.state_dict(), MODELS / f"{name}_multi_shared.pt")
    out = {"architecture": arch, "sampler": sampler, "controls": controls, "shared_train_seconds": shared_seconds,
           "shared_history": shared_history, "points": []}
    for p_index, point in enumerate(spec_multi["points"]):
        case = point_case(base, point)
        extra = normalise(point, ranges).to(DEVICE)
        mean, change, q_seconds = net_mean(shared, extra)
        index = 2000 + 10 * p_index
        spec = dict(sampler, controls=controls, network="shared")
        shared_row = measure(case, spec, index, "final", RULE["selection_replications"], net=shared,
                             net_mean=mean, net_extra=extra, extra_setup=q_seconds)
        torch.manual_seed(seed_block("training", 101 + p_index))
        own = build_net(case, arch)
        own_seconds, own_history = train(own, case, payoff_target, training["steps"], training["batch"],
                                         seed_block("training", 101 + p_index), training["lr"])
        own_mean, own_change, own_q = net_mean(own)
        own_row = measure(case, dict(sampler, controls=controls, network="own"), index + 1, "final",
                          RULE["selection_replications"], net=own, net_mean=own_mean,
                          extra_setup=own_seconds + own_q)
        classical_row = measure(case, best(read(f"{name}_classical.json"))["spec"], index + 2, "final",
                                RULE["selection_replications"])
        for row in (shared_row, own_row, classical_row):
            del row["values"], row["seconds"]
        out["points"].append({"point": point, "shared": shared_row, "shared_quadrature_change": change,
                              "own": own_row, "own_train_seconds": own_seconds, "own_history": own_history,
                              "own_quadrature_change": own_change, "classical": classical_row})
        print("multi", point, shared_row["summary"]["efficiency"], own_row["summary"]["efficiency"],
              classical_row["summary"]["efficiency"], flush=True)
    save("multi.json", out)


STAGES = {
    "classical": stage_classical, "train": stage_train, "network": stage_network,
    "final": stage_final, "reference": stage_reference,
}


def main():
    parser = argparse.ArgumentParser(description="Heston basket study: every stage, or one.")
    parser.add_argument("stage", choices=["all", "multi", "rerun", "report"] + list(STAGES))
    parser.add_argument("--case", choices=list(CONFIG["cases"]), default=None)
    args = parser.parse_args()
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    cases = [args.case] if args.case else list(CONFIG["cases"])
    if args.stage == "all":
        for name in cases:
            for stage in ("reference", "classical", "train", "network", "final"):
                STAGES[stage](name)
        stage_multi()
        for name in cases:
            stage_final(name, "rerun")
    elif args.stage == "multi":
        stage_multi()
    elif args.stage == "rerun":
        for name in cases:
            stage_final(name, "rerun")
    elif args.stage == "report":
        from report import write_report
        write_report(RAW, RESULTS)
        return
    else:
        for name in cases:
            STAGES[args.stage](name)
    from report import write_report
    write_report(RAW, RESULTS)


if __name__ == "__main__":
    main()
