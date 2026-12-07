#!/usr/bin/env python3
"""Iterated tight-edge lexicographic reduction on the constant-tail queue corpus.

Corpus: exactly the one of constant_tail_mixed_rank_synthesis.solve, i.e. every
invariant queue of length 1..L (tails 2, 3) and its one-step normalized
successor.  A transition is a retreat iff the successor ends in 2.

Homogeneous target (SCOPE.md): a lexicographic vector of width-w factor ranks,
each bounded below, nonincreasing on every still-unranked transition, such that
every retreat is eventually strict.  This certifies finitely many retreats per
orbit; it is weaker than, and different from, the refuted budget form
``rank <= mixed_budget``.

Classes (both fixed cones, so the reduction stalls after one stage and a
lexicographic rank exists iff an additive one does):
  nonneg   : every factor weight >= 0;
  dbnormal : interior factor weight = r_f + p[prefix] - p[suffix], r_f >= 0,
             p free, pad-containing factor weights free.  This is exactly the
             set of width-w factor ranks bounded below on ALL words over the
             queue alphabet (no negative de Bruijn cycle), the analogue of the
             OBOC normal form.
Exact integer component and exact integer residual witness as in rw_lex.py.
"""

from __future__ import annotations

import argparse
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "p1-period2-invariant"))
from constant_tail_queue import normalize_queue, queue_step  # noqa: E402
from constant_tail_retreat_budget import invariant_queues  # noqa: E402

PADS = {8, 9}
LEFT, RIGHT = 8, 9


def factors(queue, width):
    """Same padding as constant_tail_mixed_rank_synthesis.factors (z3-free copy)."""
    padded = (LEFT,) * (width - 1) + tuple(queue) + (RIGHT,) * (width - 1)
    return tuple(padded[i : i + width] for i in range(len(padded) - width + 1))


def corpus(max_length: int):
    seen, edges = set(), []
    for length in range(1, max_length + 1):
        for tail in (2, 3):
            for q in invariant_queues(length, tail):
                if q in seen:
                    continue
                seen.add(q)
                nxt = queue_step(q, tail)
                if nxt is None:
                    continue
                s = normalize_queue(nxt.queue, tail)
                assert len(s) == len(q) + 1
                edges.append((q, s, int(s[-1] == 2)))
    return len(seen), edges


def build(edges, width, cls):
    fidx: dict = {}
    def count(q):
        c = {}
        for f in factors(q, width):
            fidx.setdefault(f, len(fidx))
            c[fidx[f]] = c.get(fidx[f], 0) + 1
        return c
    raw = [(count(q), count(s), r) for q, s, r in edges]
    nf = len(fidx)
    D = np.zeros((len(raw), nf))
    for i, (a, b, _) in enumerate(raw):
        for k, v in b.items():
            D[i, k] += v
        for k, v in a.items():
            D[i, k] -= v
    retreat = [r for _, _, r in raw]
    inv = {v: k for k, v in fidx.items()}
    if cls == "nonneg":
        W = np.eye(nf)
        nonneg = [True] * nf
    else:
        interior = [k for k in range(nf) if not (set(inv[k]) & PADS)]
        pads = [k for k in range(nf) if set(inv[k]) & PADS]
        grams = sorted({inv[k][:-1] for k in interior} | {inv[k][1:] for k in interior})
        gidx = {g: i for i, g in enumerate(grams)}
        nz = len(interior) + len(grams) + len(pads)
        W = np.zeros((nf, nz))
        for j, k in enumerate(interior):
            W[k, j] = 1.0
            W[k, len(interior) + gidx[inv[k][:-1]]] += 1.0
            W[k, len(interior) + gidx[inv[k][1:]]] -= 1.0
        for j, k in enumerate(pads):
            W[k, len(interior) + len(grams) + j] = 1.0
        nonneg = [True] * len(interior) + [False] * (len(grams) + len(pads))
    return D @ W, retreat, nonneg, D.astype(int), W


def reduce(M, nonneg):
    m, nz = M.shape
    live = list(range(m))
    stages = []
    zb = [(0.0, 1e4) if nn else (-1e4, 1e4) for nn in nonneg]
    while live:
        A = np.hstack([M[live], np.eye(len(live))])
        res = linprog(np.concatenate([np.zeros(nz), -np.ones(len(live))]), A_ub=A,
                      b_ub=np.zeros(len(live)), bounds=zb + [(0, 1)] * len(live), method="highs")
        assert res.success
        strict = {i for i in range(len(live)) if res.x[nz + i] > 0.5}
        if not strict:
            break
        rhs = np.array([-1.0 if i in strict else 0.0 for i in range(len(live))])
        r2 = linprog(np.zeros(nz), A_ub=M[live], b_ub=rhs,
                     bounds=[(0, 10**6) if nn else (-10**6, 10**6) for nn in nonneg],
                     integrality=np.ones(nz), method="highs", options={"time_limit": 300})
        assert r2.success
        z = [int(round(v)) for v in r2.x]
        Mi = M.astype(int)  # W entries are integers, so M is integral
        ok = all(int(Mi[live[i]] @ np.array(z)) <= (-1 if i in strict else 0)
                 for i in range(len(live))) and all(v >= 0 for v, nn in zip(z, nonneg) if nn)
        assert ok
        stages.append({"removed": len(strict), "z_nonzero": sum(1 for v in z if v)})
        live = [live[i] for i in range(len(live)) if i not in strict]
    return live, stages


def witness(M, nonneg, rows):
    """Integer y >= 1 on rows with y^T M >= 0 on nonneg coords, == 0 on free."""
    R = M[rows].astype(int)
    k = len(rows)
    nn = [j for j, t in enumerate(nonneg) if t]
    fr = [j for j, t in enumerate(nonneg) if not t]
    res = linprog(np.ones(k),
                  A_ub=-R[:, nn].T if nn else None, b_ub=np.zeros(len(nn)) if nn else None,
                  A_eq=R[:, fr].T if fr else None, b_eq=np.zeros(len(fr)) if fr else None,
                  bounds=[(1, 10**5)] * k, integrality=np.ones(k), method="highs",
                  options={"time_limit": 600})
    if not res.success:
        return None, False
    y = [int(round(v)) for v in res.x]
    agg = [sum(y[t] * int(R[t, j]) for t in range(k)) for j in range(R.shape[1])]
    ok = (all(v >= 1 for v in y) and all(agg[j] >= 0 for j in nn)
          and all(agg[j] == 0 for j in fr))
    return y, ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-length", type=int, default=10)
    ap.add_argument("--widths", type=int, nargs="+", default=[1, 2, 3, 4])
    ap.add_argument("--classes", nargs="+", default=["nonneg", "dbnormal"])
    ap.add_argument("--out", default=str(HERE / "queue-lex.json"))
    args = ap.parse_args()
    nq, edges = corpus(args.max_length)
    print(f"corpus queues={nq} transitions={len(edges)} retreats={sum(e[2] for e in edges)} "
          f"(every successor one symbol longer: DAG)", flush=True)
    results = []
    for cls in args.classes:
        for w in args.widths:
            M, retreat, nonneg, D, W = build(edges, w, cls)
            live, stages = reduce(M, nonneg)
            res_retreat = [i for i in live if retreat[i]]
            y, ok = witness(M, nonneg, live) if live else (None, None)
            # retreat-only witness: blocks the retreats themselves
            yr, okr = witness(M, nonneg, [i for i in live if retreat[i]]) if res_retreat else (None, None)
            r = {"class": cls, "width": w, "transitions": len(edges), "stages": stages,
                 "residual": len(live), "residual_retreats": len(res_retreat),
                 "residual_witness_verified": ok,
                 "residual_witness_mass": sum(y) if y else None,
                 "residual_witness_y": y,
                 "retreat_only_witness_verified": okr,
                 "residual_edges": [[list(edges[i][0]), list(edges[i][1]), edges[i][2]] for i in live]}
            if w in (2, 3, 4):
                r["residual_rows_M"] = [[int(v) for v in M[i]] for i in live]
                r["nonneg_mask"] = [bool(t) for t in nonneg]
            print({k: v for k, v in r.items() if k not in ("residual_edges", "residual_witness_y", "residual_rows_M", "nonneg_mask")}, flush=True)
            results.append(r)
    Path(args.out).write_text(json.dumps({"max_length": args.max_length, "queues": nq,
                                          "results": results}))


if __name__ == "__main__":
    main()
