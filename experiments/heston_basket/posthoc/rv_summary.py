import json
import sys

import numpy as np

import rv_run
from heston.measure import bootstrap_ratio


def pooled(name, top, bottom, seed):
    runs = [rv_run.read(f"{name}_{kind}.json") for kind in ("final", "rerun")]
    a = [sum((r[top][k] for r in runs), []) for k in ("values", "seconds")]
    b = [sum((r[bottom][k] for r in runs), []) for k in ("values", "seconds")]
    ratio = (np.var(b[0], ddof=1) * np.mean(b[1])) / (np.var(a[0], ddof=1) * np.mean(a[1]))
    low, high = bootstrap_ratio(a, b, 10000, seed)
    return ratio, low, high


def spread(name):
    logs = np.log([r["ratio"] for r in rv_run.read(f"{name}_spread.json")["rows"]])
    half = 1.96 * logs.std(ddof=1) / np.sqrt(logs.size)
    return logs.size, np.exp(logs.mean()), np.exp(logs.mean() - half), np.exp(logs.mean() + half)


def main():
    for name in ("B", "A"):
        for i, (top, bottom) in enumerate((("author_network", "review_classical"), ("author_network", "author_classical"),
                                           ("review_classical", "author_classical"), ("net_basis", "author_network"),
                                           ("review_network", "review_classical"))):
            ratio, low, high = pooled(name, top, bottom, rv_run.SEEDS["bootstrap"] + 50 + i)
            print(f"{name} final+rerun pooled, 2000 replications each: {top} / {bottom} {ratio:.3f} [{low:.3f}, {high:.3f}]")
        for kind in ("final", "rerun"):
            run = rv_run.read(f"{name}_{kind}.json")
            for key in ("author_network", "author_classical", "review_classical", "review_network", "net_basis"):
                s = np.asarray(run[key]["seconds"])
                print(f"  {name} {kind} {key}: seconds median {np.median(s):.5f} mean {s.mean():.5f} max {s.max():.5f}"
                      f" first-100 mean {s[:100].mean():.5f} gpu {run[key]['gpu']['other_gpu_processes']}")
    count, middle, low, high = spread("B")
    print(f"B {count} trainings: geometric mean network / author classical {middle:.3f} [{low:.3f}, {high:.3f}]")


if __name__ == "__main__":
    main()
