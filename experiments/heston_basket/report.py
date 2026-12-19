import json
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def read(raw, name):
    path = raw / name
    return json.loads(path.read_text()) if path.exists() else None


def fmt(x, digits=4):
    if x is None:
        return "n/a"
    if isinstance(x, str):
        return x
    if x == 0:
        return "0"
    if abs(x) >= 1000 or abs(x) < 0.001:
        return f"{x:.3e}"
    return f"{x:.{digits}g}"


def plain_row(rows):
    return next(r for r in rows if r["spec"]["sampler"] == "plain" and r["spec"]["controls"] == "none")


def bias(row, ref):
    s = row["summary"]
    se = math.sqrt(s["variance"] / s["replications"] + ref["se"] ** 2)
    return (s["mean"] - ref["price"]) / se


def method_table(rows, plain, top, ref, network=False):
    head = "| method | parameters | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |" if network else \
        "| method | variance ratio vs plain | efficiency vs best classical | bias z | setup s | batch |"
    out = [head, "|" + " --- |" * (head.count("|") - 1)]
    for r in sorted(rows, key=lambda r: -r["summary"]["efficiency"]):
        s = r["summary"]
        cells = [r["label"]]
        if network:
            cells.append(str(r["parameters"]))
        cells += [fmt(plain["summary"]["variance"] / s["variance"]), fmt(s["efficiency"] / top["summary"]["efficiency"]),
                  f"{bias(r, ref):.2f}", fmt(r["setup_seconds"], 3), str(r["tuning"]["batch"])]
        out.append("| " + " | ".join(cells) + " |")
    return out


def best(rows):
    return max(rows, key=lambda r: r["summary"]["efficiency"])


def training_table(infos):
    out = ["| network | target | parameters | train s | final loss / variance | quadrature change | quadrature - brute force | brute force se |",
           "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for i in infos:
        out.append(f"| {i['name']} | {i['target']} | {i['parameters']} | {i['train_seconds']:.1f} | {fmt(i['history'][-1][1])} | "
                   f"{fmt(i['quadrature_change'])} | {fmt(i['mean'] - i['brute_force_mean'])} | {fmt(i['brute_force_se'])} |")
    return out


def final_table(final):
    c = final["comparison"]
    lines = ["| side | method | mean | variance of one pricing | seconds | efficiency | setup s |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for side in ("classical", "network"):
        r = final[side]
        s = r["summary"]
        lines.append(f"| {side} | {r['label']} | {s['mean']:.5f} | {fmt(s['variance'])} | {fmt(s['seconds'])} | {fmt(s['efficiency'])} | {fmt(r['setup_seconds'], 3)} |")
    lo, hi = c["ratio_interval"]
    lines += ["",
              f"- efficiency ratio network / classical: {c['ratio']:.4g}, 95% interval [{lo:.4g}, {hi:.4g}], network wins: {c['wins']}",
              f"- with setup time at standard error 0.01: {c['ratio_with_training']:.4g}, network wins: {c['wins_with_training']}, no interval since setup time dominates and every resample gives this value to four digits",
              f"- seconds for one pricing at standard error 0.01: network {fmt(c['seconds_at_target']['network'])}, classical {fmt(c['seconds_at_target']['classical'])}",
              f"- pricings before the network's setup pays back: {c['payback_pricings'] if c['payback_pricings'] is not None else 'never'}"]
    return lines


def size_figure(name, net_rows, top, plain, path):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    groups = {}
    for r in net_rows:
        net = r["spec"]["network"]
        if "_d2_" not in net or r["spec"]["sampler"] != "plain":
            continue
        groups.setdefault(net.split("_")[0], []).append(r)
    for target, rows in sorted(groups.items()):
        rows.sort(key=lambda r: r["parameters"])
        x = [r["parameters"] for r in rows]
        axes[0].plot(x, [plain["summary"]["variance"] / r["summary"]["variance"] for r in rows], "o-", label=target)
        axes[1].plot(x, [r["summary"]["efficiency"] / top["summary"]["efficiency"] for r in rows], "o-", label=target)
    axes[0].set_ylabel("variance ratio vs plain Monte Carlo")
    axes[1].set_ylabel("efficiency / best classical")
    axes[1].axhline(1.0, color="grey", lw=0.8)
    for ax in axes:
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("network parameters (2 directions)")
        ax.legend()
    fig.suptitle(f"case {name}: size of the network")
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def reproduction_table(classical, net_rows, infos, target):
    plain = plain_row(classical)
    var_path = plain["summary"]["variance"] * plain["spec"].get("paths", 262144)
    paths = var_path / target ** 2
    plain_seconds = plain["summary"]["seconds"] * paths / 262144
    lines = ["| method | variance ratio vs plain | cost | speed-up |", "| --- | --- | --- | --- |",
             "| paper, method 2, Table 5 | 502.49 | 1.27 | 395.66 |"]
    payoff = [r for r in net_rows if r["spec"]["sampler"] == "plain" and r["spec"]["network"].startswith("payoff")]
    picks = [("ours, method 2, best payoff network", max(payoff, key=lambda r: r["summary"]["efficiency"])),
             ("ours, best classical", best(classical)), ("ours, best network", best(net_rows))]
    for title, r in picks:
        ratio = plain["summary"]["variance"] / r["summary"]["variance"]
        seconds = r["summary"]["seconds"] * paths / r["spec"].get("paths", 262144)
        cost = (r["setup_seconds"] + seconds) / plain_seconds
        lines.append(f"| {title}: {r['label']} | {fmt(ratio)} | {fmt(cost)} | {fmt(ratio / cost)} |")
    lines += ["", f"Cost is (setup + pricing time) / plain pricing time, both at the {paths:.0f} paths plain Monte Carlo needs for a standard error of {target}."]
    return lines


def multi_table(multi):
    lines = [f"Architecture {multi['architecture']}, sampler {multi['sampler']}, classical controls {multi['controls']}. "
             f"Shared network trained once in {multi['shared_train_seconds']:.1f} s.", "",
             "| strike | vol | correlation | shared / classical | own / classical | own train s |", "| --- | --- | --- | --- | --- | --- |"]
    for p in multi["points"]:
        c = p["classical"]["summary"]["efficiency"]
        q = p["point"]
        lines.append(f"| {q['strike']} | {q['vol']} | {q['correlation']} | {fmt(p['shared']['summary']['efficiency'] / c)} | "
                     f"{fmt(p['own']['summary']['efficiency'] / c)} | {p['own_train_seconds']:.1f} |")
    return lines


def write_report(raw, results):
    lines = ["# Heston basket study: tables", "", "Written by `run.py report` from the files in `raw/`.", ""]
    for name in ("A", "B"):
        ref = read(raw, f"{name}_reference.json")
        classical = read(raw, f"{name}_classical.json")
        if ref is None or classical is None:
            continue
        plain = plain_row(classical)
        top = best(classical)
        lines += [f"## Case {name}", "", f"Reference price {ref['price']:.6f}, standard error {ref['se']:.2e} ({ref['paths']} paths of {ref['spec']['sampler']} with {ref['spec']['controls']}).", "",
                  "### Classical methods, selection seeds", ""]
        lines += method_table(classical, plain, top, ref) + [""]
        infos = read(raw, f"{name}_networks.json")
        if infos:
            lines += ["### Trained networks", ""] + training_table(infos) + [""]
        net_rows = read(raw, f"{name}_network.json")
        if net_rows:
            lines += ["### Network methods, selection seeds", ""] + method_table(net_rows, plain, top, ref, True) + [""]
            size_figure(name, net_rows, top, plain, results / f"size_{name}.png")
        if name == "A" and net_rows and infos:
            lines += ["### Reproduction of the paper's Table 5, Asian column", ""] + reproduction_table(classical, net_rows, infos, 0.01) + [""]
        for kind in ("final", "rerun"):
            final = read(raw, f"{name}_{kind}.json")
            if final:
                lines += [f"### {kind.capitalize()} comparison, {kind} seeds", ""] + final_table(final) + [""]
    multi = read(raw, "multi.json")
    if multi:
        lines += ["## One network for many parameters, case B, final seeds", ""] + multi_table(multi) + [""]
    (results / "tables.md").write_text("\n".join(lines) + "\n")
