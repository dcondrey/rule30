#!/usr/bin/env python3
"""Exhaustive pinned-lifetime census of the integer signature maps below 2^N.

For each rule (30, 210), schedule (001, 011) and starting phase, every start
``x < 2^N`` is iterated under the pinned map until its first pin failure.
Records: the lifetime histogram, the maximum lifetime ``L(n)`` over ``x < 2^n``
for every ``n <= N``, the number of survivors at each time, the starts that
outlive the vectorised horizon (continued with Python integers), and, for every
accepted transition, whether each candidate descent measure ever increases.

Writes ``census-<N>.json``.  Usage: ``census.py [N] [long_cap]``.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from integer_map import SCHEDULES, lifetime  # noqa: E402

U = np.uint64
ONE = U(1)


def popcount(a: np.ndarray) -> np.ndarray:
    a = a - ((a >> ONE) & U(0x5555555555555555))
    a = (a & U(0x3333333333333333)) + ((a >> U(2)) & U(0x3333333333333333))
    a = (a + (a >> U(4))) & U(0x0F0F0F0F0F0F0F0F)
    return (a * U(0x0101010101010101)) >> U(56)


def v2(a: np.ndarray) -> np.ndarray:
    """2-adic valuation (trailing zeros); 64 for zero."""
    low = a & (U(0) - a)
    return popcount(low - ONE)


MEASURES = {
    "popcount": lambda a: popcount(a),
    "one_blocks": lambda a: popcount(a & ~(a << ONE)),
    "v2_x": lambda a: v2(a),
    "v2_x_plus_1": lambda a: v2(a + ONE),
    "v2_x_xor_half": lambda a: v2(a ^ (a >> ONE)),
    "zero_blocks_interior": lambda a: popcount((~a) & (a << ONE)),
}


def h30_np(x: np.ndarray, c: int) -> np.ndarray:
    out = (x >> ONE) ^ (x | (x << ONE))
    if c:
        out ^= (x & ONE) ^ ONE
    return out


def h210_np(x: np.ndarray, c: int) -> np.ndarray:
    out = (x >> ONE) ^ ((~x) & (x << ONE))
    if c:
        out ^= (x & ONE) ^ ONE
    return out


def ones_run_rest(x: int, rule: int, cap: int) -> int | None:
    from integer_map import h30, h210
    for t in range(cap):
        if (x & 1) != 1:
            return t
        x = h30(x, 0) if rule == 30 else h210(x, 0)
    return None


def run(rule: int, name: str, phase: int, n_bits: int, long_cap: int) -> dict:
    ones_run = name == "ones"  # zero wall, parity pinned to one at every step: longest all-ones parity run
    sched = (0, 0, 0) if ones_run else SCHEDULES[name]
    total = 1 << n_bits
    x = np.arange(total, dtype=U)
    idx = np.arange(total, dtype=np.uint32)
    death = np.full(total, -1, dtype=np.int32)
    horizon = 62 - n_bits  # bit length stays below 64 within the vectorised horizon
    alive_counts = [total]
    increases = {m: {"count": 0, "first": None} for m in MEASURES}
    transitions = 0
    for t in range(horizon):
        c = sched[(phase + t) % 3]
        c_next = sched[(phase + t + 1) % 3]
        if c == 1 or ones_run:
            want = 1 if ones_run else ((1 - c_next) if rule == 30 else c_next)
            ok = (x & ONE) == U(want)
            death[idx[~ok]] = t
            x = x[ok]
            idx = idx[ok]
        if x.size == 0:
            alive_counts.append(0)
            break
        y = h30_np(x, c) if rule == 30 else h210_np(x, c)
        for m, f in MEASURES.items():
            before = f(x)
            after = f(y)
            bad = after > before
            k = int(bad.sum())
            if k:
                increases[m]["count"] += k
                if increases[m]["first"] is None:
                    j = int(np.argmax(bad))
                    increases[m]["first"] = {"start": int(idx[j]), "time": t, "x": int(x[j]),
                                             "before": int(before[j]), "after": int(after[j])}
        transitions += int(x.size)
        x = y
        alive_counts.append(int(x.size))
    survivors = [(int(i), int(v)) for i, v in zip(idx.tolist(), x.tolist())]
    long_lived = []
    immortal_candidates = []
    for start, value in survivors:
        if ones_run:
            rest = ones_run_rest(value, rule, long_cap - horizon)
        else:
            rest = lifetime(value, phase + horizon, sched, rule, long_cap - horizon)
        if rest is None:
            death[start] = long_cap
            immortal_candidates.append(start)
        else:
            death[start] = horizon + rest
        long_lived.append(start)
    hist = np.bincount(death)
    per_n = []
    for n in range(n_bits + 1):
        seg = death[: 1 << n]
        per_n.append({"n": n, "L": int(seg.max()), "argmax": int(seg.argmax())})
    top = np.argsort(-death)[:8]
    return {
        "rule": rule, "schedule": name, "phase": phase, "n_bits": n_bits,
        "vector_horizon": horizon, "long_cap": long_cap,
        "histogram": {str(i): int(v) for i, v in enumerate(hist) if v},
        "alive_counts": alive_counts,
        "L_of_n": per_n,
        "longest": [{"x": int(i), "lifetime": int(death[i])} for i in top],
        "beyond_horizon": len(long_lived),
        "immortal_candidates_at_cap": immortal_candidates[:20],
        "immortal_candidate_count": len(immortal_candidates),
        "accepted_transitions": transitions,
        "measure_increases": increases,
    }


def main() -> None:
    n_bits = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    long_cap = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    out = {"date": "2026-09-29", "n_bits": n_bits, "runs": []}
    for rule in (30, 210):
        for name in (*SCHEDULES, "ones"):
            for phase in (range(3) if name != "ones" else (0,)):
                t0 = time.time()
                r = run(rule, name, phase, n_bits, long_cap)
                r["seconds"] = round(time.time() - t0, 1)
                out["runs"].append(r)
                print(rule, name, phase, "L(N)=", r["L_of_n"][-1]["L"], "beyond", r["beyond_horizon"],
                      "immortal@cap", r["immortal_candidate_count"],
                      "increases", {m: v["count"] for m, v in r["measure_increases"].items()},
                      f"{r['seconds']}s", flush=True)
    out["sha256_self"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (HERE / f"census-{n_bits}.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
