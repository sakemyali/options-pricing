import argparse
import json
import math
import pathlib
import sys
import time

import numpy as np
import torch

HERE = pathlib.Path(__file__).resolve().parent
BASKET = HERE.parent
sys.path.insert(0, str(BASKET))
sys.path.insert(0, str(HERE))

from heston.measure import Method, bootstrap_ratio, gpu_others, gpu_utilization, replicate, summary, tune
from heston.model import case_from_config
from heston.network import DirectionNet
from rv.basis import network_directions, phd_vectors, review_directions
from rv.methods import ReviewMethod

DEVICE = torch.device("cuda")
CONFIG = json.loads((BASKET / "config.json").read_text())
RAW = BASKET.parent.parent / "results" / "heston" / "raw"
MODELS = BASKET / "out" / "models"
OUT = HERE / "results"
SEEDS = {"pilot": 1_100_000_000, "phd": 1_200_000_000, "selection": 1_300_000_000, "final": 1_400_000_000,
         "tuning": 1_500_000_000, "bootstrap": 1_600_000_000, "rerun": 1_700_000_000, "training": 1_800_000_000,
         "spread": 1_900_000_000, "per_method": 10000}
RULE = CONFIG["rule"]
PHD_PAIRS = 1 << 20


def seed_block(kind, index):
    return SEEDS[kind] + index * SEEDS["per_method"]


def case_named(name):
    return case_from_config(name, CONFIG["cases"][name])


def author_info(name, key):
    infos = json.loads((RAW / f"{name}_networks.json").read_text())
    return next(i for i in infos if i["name"] == key)


def author_best(name, kind):
    rows = json.loads((RAW / f"{name}_{kind}.json").read_text())
    return max(rows, key=lambda r: r["summary"]["efficiency"])


def load_author_net(case, name, info):
    spec = info["spec"]
    net = DirectionNet(case.steps, 2 * case.assets, spec["directions"], spec["width"], spec["depth"]).to(DEVICE)
    net.load_state_dict(torch.load(MODELS / f"{name}_{info['name']}.pt", map_location=DEVICE))
    net.eval()
    return net


def network_setup(info):
    return info["train_seconds"] + info["target_pilot_seconds"] + info["quadrature_seconds"]


def phd_for(case, index, count):
    if count == 0:
        return [], 0.0, []
    torch.cuda.synchronize()
    start = time.perf_counter()
    vectors, values = phd_vectors(case, "multi_fit1d", count, PHD_PAIRS, seed_block("phd", index), DEVICE)
    torch.cuda.synchronize()
    return vectors, time.perf_counter() - start, values


CANDIDATES = [
    {"name": "anti/cond", "sampler": "antithetic", "variance": False, "phd": 0, "extra": True},
    {"name": "anti/var2d", "sampler": "antithetic", "variance": True, "phd": 0, "extra": False},
    {"name": "anti/var2d+cond", "sampler": "antithetic", "variance": True, "phd": 0, "extra": True},
    {"name": "anti/phd3", "sampler": "antithetic", "variance": False, "phd": 3, "extra": False},
    {"name": "anti/var+phd3", "sampler": "antithetic", "variance": True, "phd": 3, "extra": False},
    {"name": "anti/var+phd3+cond", "sampler": "antithetic", "variance": True, "phd": 3, "extra": True},
    {"name": "anti/var+phd5+cond", "sampler": "antithetic", "variance": True, "phd": 5, "extra": True},
    {"name": "plain/var+phd3+cond", "sampler": "plain", "variance": True, "phd": 3, "extra": True},
]


def build_review(case, cand, index, net=None, net_mean=None):
    vectors, phd_seconds, values = phd_for(case, index, cand["phd"])
    directions = None
    if cand["variance"] or cand["phd"]:
        directions = review_directions(case, cand["variance"], vectors)
    spec = {"sampler": cand["sampler"], "controls": "multi_fit1d", "extra": cand["extra"]}
    method = ReviewMethod(case, spec, DEVICE, directions, net=net, net_mean=net_mean)
    method.fit(RULE["pilot_paths"], seed_block("pilot", index))
    method.setup_extra = phd_seconds
    return method, values


def author_method(case, name, which, index):
    row = author_best(name, which)
    spec = row["spec"]
    net, net_mean, extra = None, None, 0.0
    if spec.get("network"):
        info = author_info(name, spec["network"])
        net = load_author_net(case, name, info)
        net_mean = info["mean"]
        extra = network_setup(info)
    method = Method(case, spec, DEVICE, seed_block("pilot", index) + 1, net, net_mean)
    method.fit(RULE["pilot_paths"], seed_block("pilot", index))
    return method, extra, row["label"]


def run(method, index, kind, count, extra_setup=0.0, label=""):
    tuning = tune(method, seed_block("tuning", index))
    state = {"other_gpu_processes": gpu_others(), "utilization_before": gpu_utilization()}
    values, seconds = replicate(method, seed_block(kind, index), count)
    out = {"label": label, "index": index, "seeds": kind, "tuning": tuning, "gpu": state,
           "setup_seconds": method.setup_seconds() + extra_setup, "values": values, "seconds": seconds,
           "summary": summary(values, seconds)}
    print(label, kind, json.dumps({k: out["summary"][k] for k in ("mean", "variance", "seconds", "efficiency")}),
          "setup", round(out["setup_seconds"], 3), "batch", tuning["batch"], "gpu", state, flush=True)
    return out


def save(name, data):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(data, indent=1))


def read(name):
    return json.loads((OUT / name).read_text())


def stage_select(name):
    case = case_named(name)
    count = RULE["selection_replications"]
    rows = []
    method, extra, label = author_method(case, name, "classical", 0)
    rows.append(dict(run(method, 0, "selection", count, extra, "author classical " + label), side="classical", cand=None))
    method, extra, label = author_method(case, name, "network", 1)
    rows.append(dict(run(method, 1, "selection", count, extra, "author network " + label), side="network", cand=None))
    for i, cand in enumerate(CANDIDATES):
        index = 10 + i
        method, values = build_review(case, cand, index)
        row = run(method, index, "selection", count, 0.0, "review " + cand["name"])
        row.update(side="review_classical", cand=cand, phd_values=values, columns=int(method.beta.numel()))
        rows.append(row)
    info = author_info(name, author_best(name, "network")["spec"]["network"])
    net = load_author_net(case, name, info)
    cand = dict(CANDIDATES[5], name="anti/var+phd3+cond+author_net")
    method, values = build_review(case, cand, 30, net=net, net_mean=info["mean"])
    row = run(method, 30, "selection", count, network_setup(info), "review " + cand["name"])
    row.update(side="review_network", cand=cand, phd_values=values, columns=int(method.beta.numel()))
    rows.append(row)
    method = net_basis_method(case, net, 31)
    row = run(method, 31, "selection", count, network_setup(info), "review anti/netdirs+basis")
    row.update(side="review_network", cand={"name": "anti/netdirs+basis"}, columns=int(method.beta.numel()))
    rows.append(row)
    save(f"{name}_select.json", rows)


def net_basis_method(case, net, index):
    spec = {"sampler": "antithetic", "controls": "multi_fit1d", "extra": False}
    method = ReviewMethod(case, spec, DEVICE, network_directions(case, net))
    method.fit(RULE["pilot_paths"], seed_block("pilot", index))
    return method


def compare(top, bottom, seed):
    target = RULE["target_standard_error"]
    a = (top["values"], top["seconds"])
    b = (bottom["values"], bottom["seconds"])
    low, high = bootstrap_ratio(a, b, RULE["bootstrap_resamples"], seed)
    t_top = top["summary"]["variance"] * top["summary"]["seconds"] / target ** 2
    t_bottom = bottom["summary"]["variance"] * bottom["summary"]["seconds"] / target ** 2
    gain = t_bottom - t_top
    extra = top["setup_seconds"] - bottom["setup_seconds"]
    return {"ratio": top["summary"]["efficiency"] / bottom["summary"]["efficiency"], "interval": [low, high],
            "with_setup": (t_bottom + bottom["setup_seconds"]) / (t_top + top["setup_seconds"]),
            "payback": math.ceil(extra / gain) if gain > 0 and extra > 0 else None}


def stage_final(name, kind="final"):
    case = case_named(name)
    rows = [r for r in read(f"{name}_select.json") if r["side"] == "review_classical"]
    best = max(rows, key=lambda r: r["summary"]["efficiency"])
    cand = best["cand"]
    count = RULE["final_replications"]
    shift = 0 if kind == "final" else 500
    out = {}
    method, extra, label = author_method(case, name, "network", 100 + shift)
    out["author_network"] = run(method, 100 + shift, kind, count, extra, "author network " + label)
    method, extra, label = author_method(case, name, "classical", 101 + shift)
    out["author_classical"] = run(method, 101 + shift, kind, count, extra, "author classical " + label)
    method, _ = build_review(case, cand, 102 + shift)
    out["review_classical"] = run(method, 102 + shift, kind, count, 0.0, "review " + cand["name"])
    out["review_classical"]["cand"] = cand
    info = author_info(name, author_best(name, "network")["spec"]["network"])
    net = load_author_net(case, name, info)
    method, _ = build_review(case, cand, 103 + shift, net=net, net_mean=info["mean"])
    out["review_network"] = run(method, 103 + shift, kind, count, network_setup(info), "review " + cand["name"] + "+author_net")
    method = net_basis_method(case, net, 104 + shift)
    out["net_basis"] = run(method, 104 + shift, kind, count, network_setup(info), "review anti/netdirs+basis")
    seed = SEEDS["bootstrap"] + shift
    out["network_vs_review"] = compare(out["author_network"], out["review_classical"], seed)
    out["network_vs_author_classical"] = compare(out["author_network"], out["author_classical"], seed + 1)
    out["review_vs_author_classical"] = compare(out["review_classical"], out["author_classical"], seed + 2)
    out["review_net_vs_review"] = compare(out["review_network"], out["review_classical"], seed + 3)
    out["net_basis_vs_network"] = compare(out["net_basis"], out["author_network"], seed + 4)
    for key in ("network_vs_review", "network_vs_author_classical", "review_vs_author_classical", "review_net_vs_review", "net_basis_vs_network"):
        print(name, kind, key, json.dumps(out[key]), flush=True)
    save(f"{name}_{kind}.json", out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["select", "final", "rerun"])
    parser.add_argument("--case", default="B")
    args = parser.parse_args()
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    if args.stage == "select":
        stage_select(args.case)
    else:
        stage_final(args.case, args.stage)


if __name__ == "__main__":
    main()
