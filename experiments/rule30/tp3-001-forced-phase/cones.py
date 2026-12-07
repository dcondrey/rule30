"""SAT right-cone test: is x_1(T) a single value over every right row under a periodic drive?

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat python -B cones.py [max_depth]

Right half-line, cells 1, 2, ...; x_t(0) = c(t) is the drive (the centre column).
Rule 30:  x_(t+1)(i) = x_t(i-1) XOR (x_t(i) OR x_t(i+1)).
Rule 210: x_(t+1)(i) = x_t(i-1) XOR (NOT x_t(i) AND x_t(i+1)).
x_1(T) depends on cells 1..T+1 at time 0, all left free (so the statement covers
every row, finite or infinite).  For each word, each zero phase i of the word, and
T = k p + i, the script asks whether x_1(T) = 0 and x_1(T) = 1 are each satisfiable.
If only one is, x_1(T + j p) takes that value for every j >= 0 and every row (the
row after j p updates is again a right row and the drive is p-periodic).
Only zero phases matter: at a drive-one time the pin does not read x_1.
Writes cones.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cascade import CNF  # noqa: E402

WORDS = ["001", "010", "100", "011", "110", "101"]


def build(rule, word, T):
    """Return solver clauses and the variable for x_1(T), triangle i + t <= T + 1."""
    f = CNF()
    p = len(word)
    cur = {i: f.new() for i in range(1, T + 2)}
    for t in range(T):
        cur[0] = f.const(int(word[t % p]))
        nxt = {}
        for i in range(1, T + 1 - t):
            a, b, c = cur[i - 1], cur[i], cur[i + 1]
            m = f.OR(b, c) if rule == 30 else f.AND(-b, c)
            nxt[i] = f.XOR(a, m)
        cur = nxt
    return f, cur[1]


def first_forced(rule, word, max_depth):
    p = len(word)
    out = {}
    for i, ch in enumerate(word):
        if ch != "0":
            continue
        rec = {"forced_at_depth": None, "value": None, "checked_through_depth": None, "both_values_seen": []}
        T = i
        while T <= max_depth:
            f, v = build(rule, word, T)
            with Solver(name="cd19", bootstrap_with=f.clauses) as s:
                can0 = s.solve(assumptions=[-v])
                can1 = s.solve(assumptions=[v])
            rec["checked_through_depth"] = T
            if can0 != can1:
                rec["forced_at_depth"] = T
                rec["value"] = 1 if can1 else 0
                break
            rec["both_values_seen"].append(T)
            T += p
        rec["both_values_seen"] = rec["both_values_seen"][-3:]
        out[f"phase{i}"] = rec
    return out


def main():
    max_depth = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    res = {"date": "2026-10-07", "max_depth": max_depth, "rule30": {}, "rule210": {}}
    for rule in (30, 210):
        for w in WORDS:
            t0 = time.time()
            r = first_forced(rule, w, max_depth)
            res[f"rule{rule}"][w] = r
            print(rule, w, {k: (v["forced_at_depth"], v["value"], v["checked_through_depth"]) for k, v in r.items()},
                  f"{time.time() - t0:.1f}s", flush=True)
    (HERE / "cones.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
