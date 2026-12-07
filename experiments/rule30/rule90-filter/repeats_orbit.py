"""Two orbit-level controls for the p1-repeats filter.

1. The period-two rung the route feeds (no finite seed has an eventually
   alternating centre) tested directly on the controls: for every finite seed
   with leftmost one at -R and support inside [-R, R], R <= RMAX, the longest
   window on which the centre column alternates strictly, over T steps. The
   catalog's Rule 30 analogue is the alt-trace fibre depth certificate k(d).
   For Rule 90 the window is provably bounded: x^(2^k) = shift(2^k) XOR
   shift(-2^k) gives centre zeros at t = 2^k and 2^k + 1 once 2^k > R + 1.

2. The lag-p centre mismatch set m_t = x^t_0 XOR x^(t+p)_0 of the singleton
   orbit, whose complement is where the paired-front refill defect eps_t of
   r30-ebb-refill-flux-mismatch vanishes identically. Counted for t in [1, T].

Writes repeats_orbit.json.  uv run --no-project python repeats_orbit.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OFF = 96
MASK = (1 << (2 * OFF)) - 1
RMAX = 7
T = 160

RULES = {
    30: lambda x: (x << 1) ^ (x | (x >> 1)),
    90: lambda x: (x << 1) ^ (x >> 1),
    150: lambda x: (x << 1) ^ (x ^ (x >> 1)),
    210: lambda x: (x << 1) ^ ((x >> 1) & ~x & MASK),
}


def bit(x, i):
    return (x >> (OFF + i)) & 1


def longest_alternating(c):
    best = cur = 1
    for i in range(1, len(c)):
        cur = cur + 1 if c[i] != c[i - 1] else 1
        best = max(best, cur)
    return best


def main():
    out = {"date": "2026-09-29", "RMAX": RMAX, "T": T, "rules": {}}
    for rule, F in RULES.items():
        per_R = {}
        for R in range(0, RMAX + 1):
            best = 0
            arg = None
            width = 2 * R  # bits at positions -R+1 .. R
            for m in range(1 << width):
                x = 1 << (OFF - R)
                for j in range(width):
                    if (m >> j) & 1:
                        x |= 1 << (OFF - R + 1 + j)
                c = [bit(x, 0)]
                y = x
                for _ in range(T):
                    y = F(y)
                    c.append(bit(y, 0))
                L = longest_alternating(c)
                if L > best:
                    best, arg = L, "".join(str(bit(x, i)) for i in range(-R, R + 1))
            per_R[R] = {"max_alternating_window": best, "seed": arg}
        # singleton lag mismatch
        seed = [1 << OFF]
        for _ in range(T + 8):
            seed.append(F(seed[-1]))
        c = [bit(s, 0) for s in seed]
        mism = {p: sum(c[t] != c[t + p] for t in range(1, T + 1)) for p in (1, 2, 4)}
        out["rules"][rule] = {"alternating_windows": per_R, "lag_mismatch_count_t1_T": mism,
                              "centre_prefix": "".join(map(str, c[:24]))}
        print(rule, {R: v["max_alternating_window"] for R, v in per_R.items()}, mism, flush=True)
    (HERE / "repeats_orbit.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
