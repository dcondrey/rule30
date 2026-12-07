"""Exhaustive pinned-lifetime census of the wall map under pin schedules, x < 2^N.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with numpy python -B census_forced.py [N] [long_cap]

Map (Rule 30): H_c(x) = (x>>1) XOR (x OR (x<<1)) XOR c(1-low(x)); Rule 210 replaces the OR
by (NOT x) AND (x<<1).  A pin schedule fixes low(x_t) at given phases of the
period-three centre word; the lifetime is the number of steps before the first
violated pin (a pin at time t is checked before step t).  Series:
  r30_001_forced : centre 001, pins phase 0 -> 0, phase 2 -> 1  (strengthened)
  r30_001_old    : centre 001, pin phase 2 -> 1                 (recomputed baseline)
  r30_011        : centre 011, pins phase 1 -> 0, phase 2 -> 1  (baseline)
  r210_001_forced: Rule 210, centre 001, pins phase 0 -> 1, phase 1 -> 1, phase 2 -> 0
  r210_011_forced: Rule 210, centre 011, pins phase 0 -> 0, phase 1 -> 1, phase 2 -> 0
                   (Rule 210 pin at a centre-zero time: x_(-1) = c(t+1) XOR x_1; cones.py finds
                    x_1 forced to 1 at phase 0 and to 0 at phase 1 of 001 from depth 6 and 4,
                    and to 1 at phase 0 of 011 from depth 3; the phase-2 pin is low = c(t+1))
Starts are processed in chunks of 2^24, vectorised for 62 - max(N,24) steps, then
continued with Python integers.  Writes census-forced-<N>.json (no per-start arrays).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
U = np.uint64
ONE = U(1)

SERIES = {
    "r30_001_forced": (30, (0, 0, 1), {0: 0, 2: 1}),
    "r30_001_old": (30, (0, 0, 1), {2: 1}),
    "r30_011": (30, (0, 1, 1), {1: 0, 2: 1}),
    "r210_001_forced": (210, (0, 0, 1), {0: 1, 1: 1, 2: 0}),
    "r210_011_forced": (210, (0, 1, 1), {0: 0, 1: 1, 2: 0}),
}


def h(x, c, rule):
    if rule == 30:
        return (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))
    return (x >> 1) ^ ((~x) & (x << 1)) ^ (c & (1 - (x & 1)))


def h_np(x, c, rule):
    out = (x >> ONE) ^ ((x | (x << ONE)) if rule == 30 else ((~x) & (x << ONE)))
    if c:
        out ^= (x & ONE) ^ ONE
    return out


def lifetime_int(x, t0, word, pins, rule, cap):
    t = t0
    while t < cap:
        p = pins.get(t % 3)
        if p is not None and (x & 1) != p:
            return t
        x = h(x, word[t % 3], rule)
        t += 1
    return None


def run(name, n_bits, phase, long_cap):
    rule, word, pins0 = SERIES[name]
    # shift so that time t corresponds to schedule position (phase + t) % 3
    pins = {(p - phase) % 3: v for p, v in pins0.items()}
    wd = tuple(word[(phase + i) % 3] for i in range(3))
    chunk_bits = min(n_bits, 24)
    horizon = 62 - max(n_bits, 24)
    hist = {}
    best_by_n = [(-1, -1)] * (n_bits + 1)
    alive_total = [0] * (horizon + 1)
    immortal = []
    for base in range(0, 1 << n_bits, 1 << chunk_bits):
        x = np.arange(base, base + (1 << chunk_bits), dtype=U)
        idx = np.arange(base, base + (1 << chunk_bits), dtype=np.int64)
        death = np.full(1 << chunk_bits, -1, dtype=np.int32)
        alive_total[0] += x.size
        for t in range(horizon):
            p = pins.get(t % 3)
            if p is not None:
                ok = (x & ONE) == U(p)
                death[(idx[~ok] - base)] = t
                x, idx = x[ok], idx[ok]
            if x.size == 0:
                break
            x = h_np(x, wd[t % 3], rule)
            alive_total[t + 1] += int(x.size)
        for i, v in zip(idx.tolist(), x.tolist()):
            life = lifetime_int(v, horizon, wd, pins, rule, long_cap)
            if life is None:
                immortal.append(i)
                life = long_cap
            death[i - base] = life
        for k, v in enumerate(np.bincount(death)):
            if v:
                hist[k] = hist.get(k, 0) + int(v)
        # L(n) over x < 2^n
        for n in range(n_bits + 1):
            if (1 << n) <= base:
                continue
            hi = min(1 << n, base + (1 << chunk_bits)) - base
            seg = death[:hi]
            j = int(seg.argmax())
            if int(seg[j]) > best_by_n[n][0]:
                best_by_n[n] = (int(seg[j]), base + j)
    return {
        "series": name, "rule": rule, "phase": phase, "pins_by_position": {str(k): v for k, v in pins0.items()},
        "n_bits": n_bits, "vector_horizon": horizon, "long_cap": long_cap,
        "L_of_n": [{"n": n, "L": L, "argmax": a} for n, (L, a) in enumerate(best_by_n)],
        "histogram": {str(k): hist[k] for k in sorted(hist)},
        "alive_counts": alive_total,
        "immortal_candidates_at_cap": immortal[:20], "immortal_candidate_count": len(immortal),
    }


def main():
    n_bits = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    long_cap = int(sys.argv[2]) if len(sys.argv) > 2 else 4000
    names = sys.argv[3].split(",") if len(sys.argv) > 3 else list(SERIES)
    out = {"date": "2026-10-07", "n_bits": n_bits, "runs": []}
    for name in names:
        for phase in range(3):
            t0 = time.time()
            r = run(name, n_bits, phase, long_cap)
            r["seconds"] = round(time.time() - t0, 1)
            out["runs"].append(r)
            print(name, "phase", phase, "L(n):", [d["L"] for d in r["L_of_n"]],
                  "immortal@cap", r["immortal_candidate_count"], f"{r['seconds']}s", flush=True)
    (HERE / f"census-forced-{n_bits}.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
