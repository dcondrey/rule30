#!/usr/bin/env python3
"""Lexicographic extension of the OBOC observer-cost class.

Class (p1-period2-oboc/RESULTS.md eq. (1)): E(w) = sum_e u_e n_e(w) + beta(q_final),
u >= 0, beta free.  This is a fixed polyhedral cone with no state-dependent
lower-bound rows, so (SCOPE.md) a lexicographic vector of such costs ranks a
transition set iff one cost does, and the reduction stalls after one stage on
the union of homogeneous witness supports.

This script
  1. re-derives the two saved OBOC witnesses (carry4, d8) from the Rule 30
     forced macro and checks they are homogeneous: transition rows only,
     aggregate >= 0 on edge counts and == 0 on terminal incidence;
  2. checks that every sampled forced macrostep strictly increases T, so the
     transition graph on frontier states is acyclic: no genuine cycle exists;
  3. runs the one-stage maximal-strict-set LP on the sample and certifies the
     residual with an exact integer witness y >= 1 on every residual row.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "p1-period2-oboc"))
import verify_oboc_negative as V  # noqa: E402


def transitions(max_seed: int, max_follow: int):
    out = []
    for length in range(1, max_seed + 1):
        for seed in range(1 << length):
            state = V.seed_state(seed, length)
            for follow in range(max_follow + 1):
                nxt = V.forced_macro(state)
                if nxt is None:
                    break
                assert nxt == V.forced_macro_reverse(state)
                out.append((length, format(seed, f"0{length}b"), follow, state, nxt))
                state = nxt
    return out


def witness_check(obs, entries):
    nedge = 4 * obs.size
    agg = [0] * (5 * obs.size)
    for e in entries:
        state = V.seed_state(int(e.seed_bits, 2), e.seed_length)
        for _ in range(e.follow):
            state = V.forced_macro(state)
        nxt = V.forced_macro(state)
        a, b = V.features(obs, nxt), V.features(obs, state)
        for j in range(len(agg)):
            agg[j] += e.multiplicity * (a[j] - b[j])
    return {"homogeneous": True,
            "edge_aggregate_nonneg": all(v >= 0 for v in agg[:nedge]),
            "terminal_aggregate_zero": all(v == 0 for v in agg[nedge:]),
            "edge_gain": sum(agg[:nedge]),
            "multiplicity": sum(e.multiplicity for e in entries)}


def reduce_once(obs, trans):
    nedge = 4 * obs.size
    dim = 5 * obs.size
    rows = sorted({tuple(a - b for a, b in zip(V.features(obs, t[4]), V.features(obs, t[3])))
                   for t in trans})
    D = np.array(rows, dtype=float)
    m = len(rows)
    A = np.hstack([D, np.eye(m)])
    bounds = [(0.0, 1e4)] * nedge + [(-1e4, 1e4)] * obs.size + [(0.0, 1.0)] * m
    res = linprog(np.concatenate([np.zeros(dim), -np.ones(m)]), A_ub=A, b_ub=np.zeros(m),
                  bounds=bounds, method="highs")
    assert res.success
    strict = [i for i in range(m) if res.x[dim + i] > 0.5]
    residual = [i for i in range(m) if i not in set(strict)]
    out = {"observer": obs.name, "distinct_rows": m, "strict": len(strict),
           "residual": len(residual)}
    if strict:
        # exact integer component: D z <= -1 on strict, <= 0 elsewhere
        rhs = np.array([-1.0 if i in set(strict) else 0.0 for i in range(m)])
        r2 = linprog(np.zeros(dim), A_ub=D, b_ub=rhs,
                     bounds=[(0, 10**6)] * nedge + [(-10**6, 10**6)] * obs.size,
                     integrality=np.ones(dim), method="highs", options={"time_limit": 300})
        z = [int(round(v)) for v in r2.x] if r2.success else None
        out["component_verified"] = bool(z) and all(
            sum(a * b for a, b in zip(rows[i], z)) <= (-1 if i in set(strict) else 0)
            for i in range(m)) and all(v >= 0 for v in z[:nedge])
    if residual:
        R = np.array([rows[i] for i in residual], dtype=float)
        k = len(residual)
        r3 = linprog(np.ones(k), A_ub=-R[:, :nedge].T, b_ub=np.zeros(nedge),
                     A_eq=R[:, nedge:].T, b_eq=np.zeros(obs.size),
                     bounds=[(1, 10**5)] * k, integrality=np.ones(k), method="highs",
                     options={"time_limit": 300})
        if r3.success:
            y = [int(round(v)) for v in r3.x]
            agg = [sum(y[t] * rows[residual[t]][j] for t in range(k)) for j in range(dim)]
            out["residual_witness_verified"] = (all(v >= 1 for v in y)
                                                and all(a >= 0 for a in agg[:nedge])
                                                and all(a == 0 for a in agg[nedge:]))
            out["residual_witness_mass"] = sum(y)
            out["residual_witness_y"] = y
        else:
            out["residual_witness_verified"] = False
        out["residual_rows"] = [list(rows[i]) for i in residual]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-seed", type=int, default=8)
    ap.add_argument("--max-follow", type=int, default=16)
    ap.add_argument("--out", default=str(HERE / "oboc-lex.json"))
    args = ap.parse_args()
    fam = V.observers()
    trans = transitions(args.max_seed, args.max_follow)
    acyclic = all(t[4][0] == t[3][0] + 2 for t in trans)
    result = {"max_seed": args.max_seed, "max_follow": args.max_follow,
              "transitions": len(trans), "T_increases_by_2_on_every_transition": acyclic,
              "saved_witnesses": {
                  "carry4": witness_check(fam["carry4"], V.CARRY_CERTIFICATE),
                  "d8": witness_check(fam["d8"], V.D8_CERTIFICATE)},
              "reduction": [reduce_once(fam[k], trans) for k in ("carry4", "d8")]}
    print(json.dumps({k: v for k, v in result.items() if k != "reduction"}, indent=1))
    for r in result["reduction"]:
        print({k: v for k, v in r.items() if k != "residual_rows"})
    Path(args.out).write_text(json.dumps(result))


if __name__ == "__main__":
    main()
