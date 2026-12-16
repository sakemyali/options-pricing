import math
import sys

import torch

from rv_run import DEVICE, case_named
from heston.measure import Method
from rv.basis import phd_vectors, review_directions
from rv.methods import ReviewMethod


def methods_for(case, pilot):
    vectors, _ = phd_vectors(case, "multi_fit1d", 3, 1 << 18, 7, DEVICE)
    directions = review_directions(case, True, vectors)
    out = {}
    for label, dirs, extra in (("base", None, False), ("extras", None, True), ("basis", directions, False),
                               ("basis+extras", directions, True)):
        method = ReviewMethod(case, {"sampler": "antithetic", "controls": "multi_fit1d", "extra": extra}, DEVICE, dirs)
        method.fit(1 << 18, pilot)
        out[label] = method
    author = Method(case, {"sampler": "antithetic", "controls": "multi_fit1d"}, DEVICE, 0)
    author.fit(1 << 18, pilot)
    out["author_float32"] = author
    return out


def main(name, pilot, count):
    methods = methods_for(case_named(name), pilot)
    values = {k: torch.tensor([m.price(555000 + r) for r in range(count)], dtype=torch.float64) for k, m in methods.items()}
    for k, v in values.items():
        d = v - values["base"]
        print(k, "mean", f"{v.mean().item():.7f}", "minus base", f"{d.mean().item():.2e}",
              "se", f"{(d.std() / math.sqrt(count)).item():.1e}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
