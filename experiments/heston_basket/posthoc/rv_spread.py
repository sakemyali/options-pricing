import json
import math
import sys

import numpy as np

import rv_run
import run as author
from heston.measure import Method, bootstrap_ratio, replicate, summary, tune

SEEDS = 2_100_000_000


def priced(method, index, count):
    method.fit(rv_run.RULE["pilot_paths"], rv_run.seed_block("pilot", index))
    tune(method, rv_run.seed_block("tuning", index))
    values, seconds = replicate(method, SEEDS + index * 10000, count)
    return {"values": values, "seconds": seconds, "summary": summary(values, seconds)}


def main(name, trainings, count):
    case = rv_run.case_named(name)
    best = rv_run.author_best(name, "network")
    info0 = rv_run.author_info(name, best["spec"]["network"])
    controls = author.residual_controls(name)
    spec = dict(best["spec"])
    rows = []
    for k in range(trainings):
        net, info = author.train_one(case, info0["spec"], "residual", controls, 2000 + k)
        net.eval()
        setup = info["train_seconds"] + info["target_pilot_seconds"] + info["quadrature_seconds"]
        network = priced(Method(case, spec, rv_run.DEVICE, 0, net, info["mean"]), 1200 + 2 * k, count)
        classical = priced(Method(case, {"sampler": "antithetic", "controls": "multi_fit1d"}, rv_run.DEVICE, 0), 1201 + 2 * k, count)
        ratio = network["summary"]["efficiency"] / classical["summary"]["efficiency"]
        low, high = bootstrap_ratio((network["values"], network["seconds"]), (classical["values"], classical["seconds"]), 10000, SEEDS + k)
        row = {"training": k, "ratio": ratio, "interval": [low, high], "setup": setup,
               "brute_force_gap_z": (info["mean"] - info["brute_force_mean"]) / info["brute_force_se"],
               "network": network["summary"], "classical": classical["summary"]}
        print(name, k, f"ratio {ratio:.3f} [{low:.3f}, {high:.3f}]", "variances", network["summary"]["variance"],
              classical["summary"]["variance"], "seconds", network["summary"]["seconds"], classical["summary"]["seconds"],
              "gap z", round(row["brute_force_gap_z"], 2), flush=True)
        rows.append(row)
    logs = np.log([r["ratio"] for r in rows])
    within = np.mean([(math.log(r["interval"][1]) - math.log(r["interval"][0])) / (2 * 1.96) for r in rows])
    out = {"rows": rows, "log_ratio_mean": float(logs.mean()), "log_ratio_sd": float(logs.std(ddof=1)),
           "mean_bootstrap_log_se": float(within)}
    print(name, "geometric mean ratio", math.exp(logs.mean()), "sd of log ratio across trainings", logs.std(ddof=1),
          "mean bootstrap se of log ratio", within, flush=True)
    rv_run.save(f"{name}_spread.json", out)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
