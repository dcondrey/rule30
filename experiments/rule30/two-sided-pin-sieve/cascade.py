"""Step 2: exact left pin cascade under the right-forced pins, and the three-valued column recursion.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project --with python-sat --with numpy python -B cascade.py \
           [J] [cones.json] [out.json] [mode]

Left coordinates: column -1 is the centre c(t) = w(t mod p) (canonical rotation, phase 0); column j >= 0 is cell
-(j+1).  Left permutivity: x_t(j+1) = f(x_(t+1)(j), x_t(j), x_t(j-1)) = x_(t+1)(j) XOR g(x_t(j), x_t(j-1)).
Column 0 at time t:  c(t) = 1 (Rule 30): 1 XOR c(t+1);  c(t) = 0 and residue t mod p right-forced to v:
c(t+1) XOR v;  otherwise free.  mode "old" drops the right-forced pins (centre-one pins only), as a baseline.

Every cell is a function of the free column-0 entries in [t, t+j], and these entries are unconstrained, so the
forced value of (t, j) depends on t mod p only.  For t < p and 1 <= j <= J the script decides forcing exactly
(random assignments discard, CaDiCaL refutes the opposite value on the triangle t + j < J + p + 1).  It also runs
the three-valued recursion on p-periodic columns over {0, 1, *} (sound, finite-state: the pair of consecutive
columns repeats, so its verdict holds for every j).  Writes cascade.json (or the named output).
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from pysat.solvers import Solver

from common import CNF, f, g

HERE = Path(__file__).resolve().parent
U = np.uint64


def col0_schedule(rule, word, forced_res):
    """Column 0 over one period: 0/1 known, None free.  forced_res: {residue: value of x_1}."""
    p = len(word)
    out = []
    for t in range(p):
        c, cn = int(word[t]), int(word[(t + 1) % p])
        if g(rule, c, 0) == g(rule, c, 1):
            out.append(cn ^ g(rule, c, 0))
        elif t in forced_res:
            out.append(cn ^ g(rule, c, forced_res[t]))
        else:
            out.append(None)
    return out


def three_valued(rule, word, col0, jmax=4000):
    """Three-valued column recursion on p-periodic columns; returns cycle data and first-one times."""
    p = len(word)

    def gv(a, b):
        if a is not None and b is not None:
            return g(rule, a, b)
        vals = {g(rule, x, y) for x in ((a,) if a is not None else (0, 1)) for y in ((b,) if b is not None else (0, 1))}
        return vals.pop() if len(vals) == 1 else None

    cols = [tuple(int(ch) for ch in word), tuple(col0)]
    seen = {(cols[0], cols[1]): 0}
    while len(cols) < jmax:
        a, b = cols[-2], cols[-1]
        nxt = []
        for t in range(p):
            m = gv(b[t], a[t])
            up = b[(t + 1) % p]
            nxt.append(None if (m is None or up is None) else up ^ m)
        cols.append(tuple(nxt))
        key = (cols[-2], cols[-1])
        if key in seen:
            start = seen[key]  # pair (cols[start], cols[start+1]) recurs
            per = len(cols) - 2 - start
            break
        seen[key] = len(cols) - 2
    # columns as left index j: cols[k] is column k-1
    cyc_cols = cols[start + 1:start + 1 + per]  # one full cycle of columns (by second member of the pair)
    has_one_cycle = all(1 in c for c in cyc_cols)
    return {
        "cycle_start_column": start, "cycle_period": per,
        "every_cycle_column_has_a_one": has_one_cycle,
        "columns_0_to_15": ["".join("*" if v is None else str(v) for v in c) for c in cols[1:17]],
        "first_column_without_one": next((k - 1 for k in range(1, len(cols)) if 1 not in cols[k]), None),
        "known_fraction_cycle": round(sum(v is not None for c in cyc_cols for v in c) / (p * per), 4),
    }


def exact_cascade(rule, word, col0, J, samples=64 * 64, seed=7):
    """Exact forcing of (t, j), t < p, 1 <= j <= J."""
    p = len(word)
    N = J + p + 1
    rng = np.random.default_rng(seed)
    K = samples // 64
    # bit-sliced columns over times 0..N-1
    cent = np.array([[~U(0) if word[t % p] == "1" else U(0)] * K for t in range(N)], dtype=U)
    c0 = np.empty((N, K), dtype=U)
    for t in range(N):
        v = col0[t % p]
        if v is None:
            c0[t] = rng.integers(0, 2 ** 63, size=K, dtype=np.int64).astype(U) | (
                rng.integers(0, 2, size=K, dtype=np.int64).astype(U) << U(63))
        else:
            c0[t] = ~U(0) if v else U(0)
    cols = [cent, c0]
    cand = {}
    for j in range(1, J + 1):
        a, b = cols[-2], cols[-1]
        L = N - j
        nxt = np.zeros((L, K), dtype=U)
        for t in range(L):
            m = np.zeros(K, dtype=U)
            # g(b_t, a_t) bit-sliced
            for x in (0, 1):
                for y in (0, 1):
                    if g(rule, x, y):
                        m |= (b[t] if x else ~b[t]) & (a[t] if y else ~a[t])
            nxt[t] = b[t + 1] ^ m
        cols.append(nxt)
        for t in range(p):
            allone = bool(np.all(nxt[t] == ~U(0)))
            allzero = bool(np.all(nxt[t] == U(0)))
            if allone or allzero:
                cand[(t, j)] = 1 if allone else 0
    forced = {}
    if cand:
        cnf = CNF()
        cvar = {}
        for t in range(N):
            cvar[(t, -1)] = cnf.const(int(word[t % p]))
            v = col0[t % p]
            cvar[(t, 0)] = cnf.new() if v is None else cnf.const(v)
        for j in range(0, J):
            for t in range(N - j - 1):
                cvar[(t, j + 1)] = cnf.gate3(rule, cvar[(t + 1, j)], cvar[(t, j)], cvar[(t, j - 1)])
        with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
            for (t, j), v in sorted(cand.items(), key=lambda kv: (kv[0][1], kv[0][0])):
                lit = cvar[(t, j)]
                if not s.solve(assumptions=[-lit if v else lit]):
                    forced[(t, j)] = v
    return forced


def analyse(args):
    rule, word, forced_res, J, mode = args
    t0 = time.time()
    p = len(word)
    if mode == "old":
        forced_res = {}
    col0 = col0_schedule(rule, word, forced_res)
    tv = three_valued(rule, word, col0)
    forced = exact_cascade(rule, word, col0, J)
    first_one = {}
    for (t, j), v in forced.items():
        if v == 1:
            first_one[j] = min(first_one.get(j, p), t)
    cols_with_one = sorted(first_one)
    missing = [j for j in range(1, J + 1) if j not in first_one]
    by_col = {}
    for (t, j), v in sorted(forced.items()):
        by_col.setdefault(j, ["."] * p)[t] = str(v)
    return {
        "word": word, "p": p, "rule": rule, "mode": mode,
        "column0": "".join("*" if v is None else str(v) for v in col0),
        "free_residues": [t for t in range(p) if col0[t] is None],
        "three_valued": tv,
        "exact": {
            "J": J,
            "forced_cells": len(forced),
            "columns_with_forced_one": len(cols_with_one),
            "last_column_with_forced_one": max(cols_with_one) if cols_with_one else None,
            "first_column_without_forced_one": missing[0] if missing else None,
            "closes_through_J": not missing,
            "forced_by_column_1_to_16": {str(j): "".join(by_col[j]) for j in sorted(by_col) if j <= 16},
            "max_column_with_any_forced_cell": max((j for (_, j) in forced), default=None),
        },
        "seconds": round(time.time() - t0, 2),
    }


def main():
    J = int(sys.argv[1]) if len(sys.argv) > 1 else 80
    src = sys.argv[2] if len(sys.argv) > 2 else "cones.json"
    out_path = HERE / (sys.argv[3] if len(sys.argv) > 3 else "cascade.json")
    mode = sys.argv[4] if len(sys.argv) > 4 else "forced"
    cones = json.loads((HERE / src).read_text() if not src.startswith("/") else Path(src).read_text())
    rule = cones["rule"]
    jobs = []
    for w, r in cones["words"].items():
        fr = {int(k): v["value"] for k, v in r["residues"][str(r["p"])].items() if v is not None}
        if mode == "forced" and not fr:
            continue
        jobs.append((rule, w, fr, J, mode))
    res = {}
    t0 = time.time()
    with Pool(9) as pool:
        for r in pool.imap_unordered(analyse, jobs):
            res[r["word"]] = r
            if r["exact"]["closes_through_J"] or r["three_valued"]["every_cycle_column_has_a_one"]:
                print("CLOSES?", r["word"], r["column0"], r["three_valued"]["every_cycle_column_has_a_one"],
                      r["exact"]["closes_through_J"], flush=True)
    summary = {
        "words": len(res),
        "three_valued_closes": sorted(w for w, r in res.items() if r["three_valued"]["every_cycle_column_has_a_one"]),
        "exact_closes_through_J": sorted(w for w, r in res.items() if r["exact"]["closes_through_J"]),
        "max_last_column_with_forced_one": max((r["exact"]["last_column_with_forced_one"] or 0) for r in res.values()),
        "seconds": round(time.time() - t0, 1),
    }
    print(json.dumps(summary))
    out = {"date": "2026-10-07", "rule": rule, "J": J, "mode": mode, "summary": summary,
           "words": {w: res[w] for w in sorted(res, key=lambda w: (len(w), w))}}
    out_path.write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
