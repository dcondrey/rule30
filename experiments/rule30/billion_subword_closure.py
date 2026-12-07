"""Closure test for the exploratory p(n) observation in RESULTS-subword-complexity-billion.md §6.

The observation: at the three largest prefix lengths, the Rule 30 column's
factor count p(n) for n in the mid-30s sits below all THREE i.i.d. seeds, i.e.
it shows slightly more repeated factors than they do.

It was not pre-registered, and counted properly it is not a signal: p(38) and
p(39) on one string share nearly all their information, 2^27/2^29/10^9 are
nested prefixes of one string, and with three seeds an exchangeable draw exceeds
the maximum of three with probability 1/4. A nominal z cannot rescue it either,
because the Poisson model E[D(n)] = A^2/2^(n+1) puts all three seeds 4-5 sd
below its own mean in the same direction, so differences read against it are not
in units of anything.

This closes it rather than leaving it to be rediscovered, with ONE statistic at
ONE (n, N) and a criterion fixed before the run:

    statistic  D(40) = (N - 39) - p(40) at N = 10^9, the length-40 factor deficit
    null       20 i.i.d. Bernoulli(1/2) streams, seeds 600000 + 7*s
    criterion  is Rule 30's D(40) inside the [min, max] of the 20 seeds?
    null rate  an exchangeable draw falls outside the range of 20 with
               probability 2/21 = 0.0952

n = 40 is chosen because it is inside the band where the observation appeared
and well clear of both the 2^n saturation regime below and the p(n) = N-n+1
saturation above. N = 10^9 is the depth the observation was made at.

Needs the 16 GB the subword tool takes, so it must not run while the
autocorrelation sweeps hold memory.

    uv run python billion_subword_closure.py <subw_binary> <workdir> <rule30.bin> <outdir>
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import time

import numpy as np

N = 1_000_000_000
NSEEDS = 20
TARGET_N = 40


def p_at(binary: str, path: pathlib.Path, n: int, label: str) -> dict:
    r = subprocess.run([binary, str(path), str(n), label],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    return {row["n"]: row for row in d["rows"]} | {"_L": d["longest_repeated_factor_L"]}


def main() -> None:
    binary, workdir, rule30, outdir = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3], pathlib.Path(sys.argv[4])
    workdir.mkdir(parents=True, exist_ok=True)
    outdir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    obj = p_at(binary, pathlib.Path(rule30), N, "rule30")
    avail = obj[TARGET_N]["windows_available"]
    d_obj = avail - obj[TARGET_N]["p_n"]
    print(f"rule30 p({TARGET_N}) = {obj[TARGET_N]['p_n']}  D = {d_obj}", flush=True)

    tmp = workdir / "closure_seed.bin"
    nulls = []
    for s in range(NSEEDS):
        rng = np.random.default_rng(600000 + 7 * s)
        np.packbits(rng.integers(0, 2, N, dtype=np.uint8), bitorder="little").tofile(tmp)
        r = p_at(binary, tmp, N, f"seed{s}")
        d = r[TARGET_N]["windows_available"] - r[TARGET_N]["p_n"]
        nulls.append({"seed": 600000 + 7 * s, "p_n": r[TARGET_N]["p_n"], "D": d, "L": r["_L"]})
        print(f"  seed {s:2d}: D({TARGET_N}) = {d}  L = {r['_L']}  ({time.time() - t0:.0f}s)", flush=True)
    tmp.unlink(missing_ok=True)

    ds = [x["D"] for x in nulls]
    inside = min(ds) <= d_obj <= max(ds)
    out = {
        "schema": "rule30.billion-subword-closure.v1",
        "closes": "RESULTS-subword-complexity-billion.md §6 exploratory observation",
        "statistic": f"D({TARGET_N}) = (N - {TARGET_N - 1}) - p({TARGET_N})",
        "N": N, "n": TARGET_N, "seeds": NSEEDS,
        "criterion_fixed_in_advance": "inside the [min, max] of the 20 i.i.d. seeds",
        "null_rate_outside": 2.0 / (NSEEDS + 1),
        "rule30": {"p_n": obj[TARGET_N]["p_n"], "D": d_obj, "L": obj["_L"]},
        "nulls": nulls,
        "null_min_D": min(ds), "null_max_D": max(ds),
        "rule30_inside_null_range": bool(inside),
        "verdict": ("CLOSED: no effect. Rule 30's length-40 factor deficit is inside the "
                    "20-seed range, so the three-seed observation was the 1/4 event it "
                    "looked like." if inside else
                    "NOT CLOSED: Rule 30's deficit is outside the 20-seed range "
                    "(null probability 2/21 = 0.095). Still not a finding on its own, and "
                    "it now warrants its own pre-registered test rather than this one."),
        "seconds": time.time() - t0,
    }
    (outdir / "subword_closure.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"\nrule30 D = {d_obj}; null range [{min(ds)}, {max(ds)}]; inside = {inside}")
    print(out["verdict"])


if __name__ == "__main__":
    main()
