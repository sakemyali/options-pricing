import sys
import time

import torch
from triton.testing import do_bench

import rv_run
from heston import kernel
from heston.measure import timed, tune
from heston.model import geometric_moments
from rv import kernel_probe, kernel_x

PATHS = 1 << 18


def bench(fn):
    return do_bench(fn, warmup=50, rep=400, return_mode="median") / 1000


def host_overhead(case, device):
    torch.cuda.synchronize()
    start = time.perf_counter()
    for _ in range(200):
        kernel.step_decay(case).to(device, torch.float32)
        for value in (case.v0, case.theta, case.correlation):
            kernel.as_param(value, device)
    torch.cuda.synchronize()
    return (time.perf_counter() - start) / 200


def method_seconds(method, seed):
    tuning = tune(method, seed)
    times = sorted(timed(method, seed + 100 + r)[1] for r in range(30))
    return times[15], tuning


def main(name):
    case = rv_run.case_named(name)
    device = rv_run.DEVICE
    info = rv_run.author_info(name, rv_run.author_best(name, "network")["spec"]["network"])
    net = rv_run.load_author_net(case, name, info)
    dirs = net.directions.detach().float()
    rows = []
    for block in (32, 64):
        rows.append((f"author kernel, plain, block {block}", bench(lambda: kernel.launch(case, PATHS, device, seed=5, block=block))))
        rows.append((f"author kernel, antithetic, block {block}", bench(lambda: kernel.launch(case, PATHS, device, seed=5, antithetic=True, block=block))))
        rows.append((f"probe kernel, antithetic, no random numbers, block {block}", bench(lambda: kernel_probe.launch(case, PATHS, device, seed=5, antithetic=True, block=block, fake=True))))
        rows.append((f"author kernel, antithetic, network's {dirs.shape[0]} directions, block {block}", bench(lambda: kernel.launch(case, PATHS, device, seed=5, antithetic=True, directions=dirs, block=block))))
        rows.append((f"review kernel, antithetic, extras, block {block}", bench(lambda: kernel_x.launch(case, PATHS, device, seed=5, antithetic=True, block=block, extra=True))))
        rows.append((f"review kernel, antithetic, extras, 4 directions, block {block}", bench(lambda: kernel_x.launch(case, PATHS, device, seed=5, antithetic=True, directions=dirs, block=block, extra=True))))
    rows.append(("author kernel, 64 paths (fixed cost of one launch)", bench(lambda: kernel.launch(case, 64, device, seed=5))))
    rows.append(("host work in launch: step_decay and three as_param", host_overhead(case, device)))
    for which in ("classical", "network"):
        method, _, label = rv_run.author_method(case, name, which, 900)
        seconds, tuning = method_seconds(method, rv_run.seed_block("tuning", 900))
        rows.append((f"author {which} {label}: one pricing, tuned {tuning['batch']}/{tuning['block']}", seconds))
    cand = next(c for c in rv_run.CANDIDATES if c["name"] == "anti/var+phd3+cond")
    method, _ = rv_run.build_review(case, cand, 901)
    seconds, tuning = method_seconds(method, rv_run.seed_block("tuning", 901))
    rows.append((f"review {cand['name']}: one pricing, tuned {tuning['batch']}/{tuning['block']}", seconds))
    method = rv_run.net_basis_method(case, net, 902)
    seconds, tuning = method_seconds(method, rv_run.seed_block("tuning", 902))
    rows.append((f"review anti/netdirs+basis: one pricing, tuned {tuning['batch']}/{tuning['block']}", seconds))
    print(f"case {name}, {PATHS} paths, median seconds, other GPU processes {rv_run.gpu_others()}")
    for label, seconds in rows:
        print(f"{seconds:.6f}  {label}")


if __name__ == "__main__":
    main(sys.argv[1])
