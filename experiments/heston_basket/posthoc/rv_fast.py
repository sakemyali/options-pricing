import json
import sys

from triton.testing import do_bench

import rv_run
from heston import kernel, measure
from rv import kernel_fast

SEEDS = 2_000_000_000


def main(name, count):
    case = rv_run.case_named(name)
    device = rv_run.DEVICE
    paths = 1 << 18
    for label, launch in (("author kernel", kernel.launch), ("four normals per call", kernel_fast.launch)):
        t = do_bench(lambda: launch(case, paths, device, seed=5, antithetic=True, block=32), warmup=50, rep=400, return_mode="median")
        print(f"{label}: antithetic kernel {t / 1000:.6f} s", flush=True)
    measure.launch = kernel_fast.launch
    reference = json.loads((rv_run.RAW / f"{name}_reference.json").read_text())
    out = {}
    for index, which in enumerate(("network", "classical")):
        method, extra, label = rv_run.author_method(case, name, which, 950 + index)
        tuning = measure.tune(method, rv_run.seed_block("tuning", 950 + index))
        values, seconds = measure.replicate(method, SEEDS + (950 + index) * 10000, count)
        s = measure.summary(values, seconds, reference["price"], reference["se"])
        out[which] = {"label": label, "values": values, "seconds": seconds, "summary": s, "tuning": tuning,
                      "setup": method.setup_seconds() + extra, "gpu": measure.gpu_others()}
        print(which, label, json.dumps(s), tuning, flush=True)
    top, bottom = out["network"], out["classical"]
    low, high = measure.bootstrap_ratio((top["values"], top["seconds"]), (bottom["values"], bottom["seconds"]), 10000, SEEDS + 1)
    ratio = top["summary"]["efficiency"] / bottom["summary"]["efficiency"]
    print(f"{name} four normals per call: efficiency network / classical {ratio:.3f} [{low:.3f}, {high:.3f}]", flush=True)
    rv_run.save(f"{name}_fast.json", {"ratio": ratio, "interval": [low, high], **out})


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
