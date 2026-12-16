import csv
import json
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

METHODS = ["plain", "antithetic", "geometric_cv", "antithetic_geometric_cv", "delta_cv", "geometric_delta_cv",
           "neural_cv", "combined_cv"]
BEST = "antithetic_geometric_cv"
TARGET_SE = 1e-3


def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def load_runs(raw, row):
    runs = read_csv(raw / row["file"])
    return {key: np.array([float(r[key]) for r in runs]) for key in ("price", "se", "seconds")}


def load_references(raw):
    refs = {}
    for row in read_csv(raw / "references.csv"):
        runs = load_runs(raw, row)
        count = len(runs["price"])
        refs[row["case"]] = (runs["price"].mean(), math.sqrt((runs["se"] ** 2).sum()) / count)
    return refs


def summarize(runs, paths, reference):
    count = len(runs["price"])
    variance = paths * runs["se"] ** 2
    inside = np.abs(runs["price"] - reference) <= 1.96 * runs["se"]
    coverage = inside.mean()
    return {
        "reps": count,
        "price": runs["price"].mean(),
        "bias_z": (runs["price"].mean() - reference) / (runs["price"].std(ddof=1) / math.sqrt(count)),
        "se": runs["se"].mean(),
        "sd_over_se": runs["price"].std(ddof=1) / runs["se"].mean(),
        "var": variance.mean(),
        "var_cv2": (variance.std(ddof=1) / variance.mean()) ** 2 / count,
        "seconds": runs["seconds"].mean(),
        "time_cv2": (runs["seconds"].std(ddof=1) / runs["seconds"].mean()) ** 2 / count,
        "coverage": coverage,
        "coverage_se": math.sqrt(coverage * (1 - coverage) / count),
        "paths": paths,
    }


def compare(m, base):
    if m is base:
        return 1.0, 0.0, 1.0, 0.0
    ratio = base["var"] / m["var"]
    ratio_se = ratio * math.sqrt(base["var_cv2"] + m["var_cv2"])
    eff = ratio * base["seconds"] / m["seconds"]
    eff_se = eff * math.sqrt(base["var_cv2"] + m["var_cv2"] + base["time_cv2"] + m["time_cv2"])
    return ratio, ratio_se, eff, eff_se


def seconds_for_target(m):
    return m["var"] * (m["seconds"] / m["paths"]) / TARGET_SE ** 2


def fmt(value, err):
    if err == 0:
        return "1 (itself)"
    digits = max(0, 2 - int(math.floor(math.log10(abs(err))))) if err > 0 else 2
    digits = min(digits, 4)
    return f"{value:.{digits}f} ± {err:.{digits}f}"


def collect(raw):
    refs = load_references(raw)
    results = {}
    for row in read_csv(raw / "manifest.csv"):
        key = (row["case"], row["method"], row["network"], int(row["paths"]))
        results[key] = summarize(load_runs(raw, row), int(row["paths"]), refs[row["case"]][0])
    return refs, results


def method_rows(case, paths, results):
    rows = [(k, v) for k, v in results.items() if k[0] == case and k[3] == paths]
    return sorted(rows, key=lambda kv: (METHODS.index(kv[0][1]), kv[0][2]))


def main_table(case, paths, refs, results):
    plain = results[(case, "plain", "none", paths)]
    geo = results[(case, "geometric_cv", "none", paths)]
    best = results[(case, BEST, "none", paths)]
    ref, ref_se = refs[case]
    lines = [f"Reference price {ref:.6f} (SE {ref_se:.1e}), {paths} paths per pricing, "
             f"pilot {paths // 10}, {plain['reps']} seeds per method.", "",
             "| method | network | var ratio vs plain | ms per pricing | efficiency vs plain "
             "| efficiency vs geometric | efficiency vs antithetic+geometric | 95% coverage | sd/SE | bias z |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for (_, method, network, _), m in method_rows(case, paths, results):
        ratio, ratio_se, eff, eff_se = compare(m, plain)
        _, _, eff_geo, eff_geo_se = compare(m, geo)
        _, _, eff_best, eff_best_se = compare(m, best)
        lines.append(f"| {method} | {network} | {fmt(ratio, ratio_se)} | {m['seconds'] * 1000:.2f} "
                     f"| {fmt(eff, eff_se)} | {fmt(eff_geo, eff_geo_se)} | {fmt(eff_best, eff_best_se)} "
                     f"| {m['coverage']:.3f} ± {m['coverage_se']:.3f} | {m['sd_over_se']:.3f} "
                     f"| {m['bias_z']:+.2f} |")
    return "\n".join(lines)


def training_table(out, results):
    lines = [f"Pricing cost is one core of the CPU to reach a standard error of {TARGET_SE:g}. "
             "Training time is wall-clock on the GPU. The analytic baseline is delta_cv for a "
             "hedge network and geometric_delta_cv for a residual network.", "",
             "| network | case | parameters | training s | network s at target | with fast tanh "
             "| analytic s at target | antithetic+geometric s at target | plain s at target "
             "| repaid vs plain after | repaid vs analytic after | repaid vs antithetic+geometric after |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for info_path in sorted(out.glob("train_*.json")):
        info = json.loads(info_path.read_text())
        network = info_path.stem.removeprefix("train_")
        case = network.split("_")[0]
        method, analytic = (("neural_cv", "delta_cv") if network.endswith("hedge")
                            else ("combined_cv", "geometric_delta_cv"))
        key = (case, method, network, 10000)
        if key not in results:
            continue
        m = seconds_for_target(results[key])
        a = seconds_for_target(results[(case, analytic, "none", 10000)])
        g = seconds_for_target(results[(case, BEST, "none", 10000)])
        p = seconds_for_target(results[(case, "plain", "none", 10000)])
        fast_key = (case, method, network + "@fast", 10000)
        f = seconds_for_target(results[fast_key]) if fast_key in results else m
        best_net = min(m, f)
        repay = lambda base: f"{math.ceil(info['train_seconds'] / (base - best_net))}" if base > best_net else "never"
        lines.append(f"| {network} | {case} | {info['parameters']} | {info['train_seconds']:.1f} "
                     f"| {m:.3f} | {f:.3f} | {a:.4f} | {g:.4f} | {p:.3f} | {repay(p)} | {repay(a)} | {repay(g)} |")
    return "\n".join(lines)


def generalization_cases(results):
    return sorted({k[0] for k in results if k[0].startswith("gen_")} | {"base"}, key=case_sort_key)


def case_sort_key(case):
    if case == "base":
        return ("strike", 100.0)
    kind, value = case.removeprefix("gen_").split("_")
    return (kind, float(value))


GEN_METHODS = [("geometric_cv", "none"), (BEST, "none"), ("delta_cv", "none"), ("geometric_delta_cv", "none"),
               ("neural_cv", "base_hedge"), ("combined_cv", "base_residual")]


def generalization_table(results):
    names = [m for m, _ in GEN_METHODS]
    lines = ["Networks trained only at the base case (S=K=100, sigma=0.2, T=1) and used unchanged. "
             "Variance ratio against plain Monte Carlo, then 95% coverage.", "",
             "| case | " + " | ".join(names) + " | combined_cv efficiency vs antithetic+geometric |",
             "|---|" + "---|" * (len(names) + 1)]
    for case in generalization_cases(results):
        plain = results[(case, "plain", "none", 10000)]
        cells = [fmt(*compare(results[(case, m, n, 10000)], plain)[:2]) for m, n in GEN_METHODS]
        both = results[(case, "combined_cv", "base_residual", 10000)]
        _, _, eff, eff_se = compare(both, results[(case, BEST, "none", 10000)])
        lines.append(f"| {case.removeprefix('gen_')} | {' | '.join(cells)} | {fmt(eff, eff_se)} |")
    lines += ["", "| case | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for case in generalization_cases(results):
        cells = [f"{results[(case, m, n, 10000)]['coverage']:.3f}" for m, n in GEN_METHODS]
        lines.append(f"| {case.removeprefix('gen_')} | {' | '.join(cells)} |")
    return "\n".join(lines)


def efficiency_figure(results, path):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
    for ax, case, title in zip(axes, ("base", "hard"), ("sigma=0.2, T=1", "sigma=0.5, T=3")):
        plain = results[(case, "plain", "none", 10000)]
        rows = [(k[1] + (" fast tanh" if k[2].endswith("@fast") else ""), m)
                for k, m in method_rows(case, 10000, results) if "w" not in k[2].split("_")[-1]]
        names = [name for name, _ in rows]
        stats = [compare(m, plain) for _, m in rows]
        y = np.arange(len(rows))
        ax.barh(y - 0.2, [s[0] for s in stats], 0.4, xerr=[s[1] for s in stats], label="variance ratio")
        ax.barh(y + 0.2, [s[2] for s in stats], 0.4, xerr=[s[3] for s in stats], label="efficiency (per CPU second)")
        ax.set_xscale("log")
        ax.set_yticks(y, names)
        ax.set_title(title)
        ax.set_xlabel("improvement over plain Monte Carlo")
    axes[0].invert_yaxis()
    axes[1].legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)


def generalization_figure(results, path):
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    for ax, kind, base_value in zip(axes, ("vol", "strike", "expiry"), (0.2, 100.0, 1.0)):
        cases = [c for c in generalization_cases(results) if c == "base" or c.startswith(f"gen_{kind}_")]
        values = [base_value if c == "base" else float(c.split("_")[-1]) for c in cases]
        order = np.argsort(values)
        for method, network in GEN_METHODS:
            stats = [compare(results[(c, method, network, 10000)], results[(c, "plain", "none", 10000)])
                     for c in cases]
            ax.errorbar(np.array(values)[order], np.array([s[0] for s in stats])[order],
                        yerr=np.array([s[1] for s in stats])[order], marker="o", capsize=3, label=method)
        ax.axvline(base_value, color="grey", linestyle=":", linewidth=1)
        ax.set_yscale("log")
        ax.set_xlabel(kind)
    axes[0].set_ylabel("variance ratio vs plain")
    axes[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(path, dpi=130)


def main():
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    refs, results = collect(raw)
    sections = [
        ("Base case: S=100, K=100, r=0.05, sigma=0.2, T=1, 12 dates", main_table("base", 10000, refs, results)),
        ("Base case with 1000 paths per pricing", main_table("base", 1000, refs, results)),
        ("Hard case: sigma=0.5, T=3, otherwise as base", main_table("hard", 10000, refs, results)),
        ("Training cost and payback", training_table(out, results)),
        ("Parameters the networks were not trained on", generalization_table(results)),
    ]
    text = "\n\n".join(f"## {title}\n\n{body}" for title, body in sections)
    (out / "tables.md").write_text(text + "\n")
    efficiency_figure(results, out / "efficiency.png")
    generalization_figure(results, out / "generalization.png")
    print(text)


if __name__ == "__main__":
    main()
