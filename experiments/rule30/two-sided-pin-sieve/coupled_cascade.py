"""Step 2c: the fully coupled two-sided cascade (left triangle tied to an exact right triangle).

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B \
           coupled_cascade.py D N [cones.json] [out.json] [word,word,...]

The pins of cascade.py keep, of the right half, only the residues on which x_1 is one value over all rows.  Here the
right half is kept whole: a free right row at global time 0 (cells 1..D+N+1, finite or infinite), the drive w from
phase 0, and from global time D a left triangle (left time s = global time D + s, D a multiple of p) whose column 0
at a centre-zero time is c(t+1) XOR x_1(t) with x_1(t) the right triangle's own variable, and at a centre-one time
1 XOR c(t+1).  The left row at time D is free.  A left cell (s, j) is forced when the opposite value is UNSAT over
all right rows and all left rows.  This contains every joint consequence of the right half that the single-cell
pins discard (correlations between free-residue samples, the right half's sample language).  Reports, per column j,
the forced cells and the least forced-one time.  Writes coupled-cascade.json (or the named output).
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from pysat.solvers import Solver

from cascade import col0_schedule, exact_cascade
from common import CNF

HERE = Path(__file__).resolve().parent
RULE = 30


def build(word, D, N):
    p = len(word)
    cnf = CNF()
    T = D + N
    cur = {i: cnf.new() for i in range(1, T + 2)}
    x1 = {0: cur[1]}
    for t in range(T):
        cur[0] = cnf.const(int(word[t % p]))
        nxt = {}
        for i in range(1, T + 1 - t):
            nxt[i] = cnf.gate3(RULE, cur[i - 1], cur[i], cur[i + 1])
        cur = nxt
        x1[t + 1] = cur[1]
    cv = {}
    for s in range(N):
        t = D + s
        c, cn = int(word[t % p]), int(word[(t + 1) % p])
        cv[(s, -1)] = cnf.const(c)
        if c == 1:
            cv[(s, 0)] = cnf.const(1 ^ cn)
        else:
            # x_(-1)(t) = c(t+1) XOR x_1(t)
            cv[(s, 0)] = x1[t] if cn == 0 else -x1[t]
    for j in range(0, N - 1):
        for s in range(N - j - 1):
            cv[(s, j + 1)] = cnf.gate3(RULE, cv[(s + 1, j)], cv[(s, j)], cv[(s, j - 1)])
    return cnf, cv


def analyse(args):
    word, D, N, pins = args
    t0 = time.time()
    p = len(word)
    cnf, cv = build(word, D, N)
    # candidates: cells forced in the pins-only cascade are forced here too; test the rest by SAT directly
    forced = {}
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        assert s.solve()
        cells = [(t, j) for j in range(1, N) for t in range(N - j)]

        def values(model):
            pos = set(l for l in model if l > 0)
            return {c: int((abs(cv[c]) in pos) == (cv[c] > 0)) for c in cells}

        base = values(s.get_model())
        both = set()
        for c in cells:
            if c in both:
                continue
            lit = cv[c]
            v = base[c]
            if s.solve(assumptions=[-lit if v else lit]):
                other = values(s.get_model())
                both |= {d for d in cells if other[d] != base[d]}
                continue
            forced[c] = v
    first_one = {}
    for (t, j), v in forced.items():
        if v:
            first_one[j] = min(first_one.get(j, 10 ** 9), t)
    pin_forced = exact_cascade(RULE, word, col0_schedule(RULE, word, pins), N - p - 1)
    pin_cols = sorted({j for (t, j), v in pin_forced.items() if v == 1})
    return {"word": word, "D": D, "N": N,
            "coupled_forced_cells": len(forced),
            "coupled_columns_with_forced_one": sorted(first_one),
            "coupled_first_one_time": {str(j): first_one[j] for j in sorted(first_one)},
            "coupled_max_column_with_forced_cell": max((j for (_, j) in forced), default=None),
            "pins_only_columns_with_forced_one": pin_cols,
            "seconds": round(time.time() - t0, 1)}


def main():
    D, N = int(sys.argv[1]), int(sys.argv[2])
    src = sys.argv[3] if len(sys.argv) > 3 else "cones.json"
    out_path = HERE / (sys.argv[4] if len(sys.argv) > 4 else "coupled-cascade.json")
    only = sys.argv[5].split(",") if len(sys.argv) > 5 else None
    cones = json.loads((HERE / src).read_text())
    jobs = []
    for w, r in cones["words"].items():
        res = r["residues"][str(r["p"])]
        fr = {int(k): v["value"] for k, v in res.items() if v is not None}
        if only and w not in only:
            continue
        if not only and not fr:
            continue
        Dw = ((D + len(w) - 1) // len(w)) * len(w)
        jobs.append((w, Dw, N, fr))
    out = {}
    with Pool(9) as pool:
        for r in pool.imap_unordered(analyse, jobs):
            out[r["word"]] = r
            print(r["word"], "coupled one-cols", len(r["coupled_columns_with_forced_one"]),
                  "max col", r["coupled_max_column_with_forced_cell"], "pins-only one-cols",
                  len(r["pins_only_columns_with_forced_one"]), f"{r['seconds']}s", flush=True)
    out_path.write_text(json.dumps({"date": "2026-10-07", "D": D, "N": N, "words": out}, indent=1) + "\n")


if __name__ == "__main__":
    main()
