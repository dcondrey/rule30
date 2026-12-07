#!/usr/bin/env python3
"""Iterated tight-edge lexicographic reduction on the RW survivor graph.

Greedy LLRF synthesis (Alias-Darte-Feautrier-Gonnord 2010) in the weight
classes of `p1-period2-invariant/rw_subinvariant_lp.py`:

  arm1 : z >= 0 (nonnegative position/symbol weights; bounded below by sign)
  arm4 : z signed, per-position-block contrast (sum_s z[k][s] = 0), and
         phi(s).z >= 0 on the lower-bound state set.

Lower-bound conventions (SCOPE.md):
  A : the lower-bound set is every survivor state of the census (fixed class);
  B : at stage k only the SOURCE states of the still-unranked edges E_k.

Stage k: LP max sum s_e, 0 <= s_e <= 1, D_e.z + s_e <= 0 on E_k, class rows.
Strict set S_k = {s_e = 1}. An exact INTEGER component z_k with D_e.z_k <= -1
on S_k, <= 0 on E_k \\ S_k and all class rows is found by MIP and checked in
integer arithmetic. At the stall an exact integer witness y >= 1 on every
residual edge is found by MIP and checked:

  arm1 : sum_e y_e D_e >= 0 componentwise;
  arm4 : sum_e y_e D_e - sum_j u_j phi(j) + E^T v = 0, u >= 0 on the allowed
         lower-bound states, v free.

Such a witness blocks every component of the class that is nonincreasing on
the residual (SCOPE.md), for every order of stage choices.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "p1-period2-invariant"))
from psi_kernel import Endpoint  # noqa: E402
from rw_subinvariant_lp import H, feature  # noqa: E402


def survivor_pairs(n: int, c: int, levels: int, K: int):
    """Same census as rw_subinvariant_lp.survivor_edges, kept as state pairs."""
    pairs: set[tuple[tuple[int, ...], tuple[int, ...]]] = set()
    lengths_ok = True
    for src in product((1, 2), repeat=n):
        st = Endpoint()
        for s in src:
            st.append(s)
        prev = src[-1]
        phi_prev = feature(st.diagonal, K)
        len_prev = len(st.diagonal)
        for _ in range(levels):
            chosen = None
            for s in (1, 2):
                col, dia = st.peek(s)
                if H(dia[n]) == 1:
                    assert chosen is None
                    chosen = (s, col, dia)
            assert chosen is not None
            s, col, dia = chosen
            if (prev == 1 and s == 1) or dia[n] != c:
                break
            phi_next = feature(dia, K)
            if len(dia) != len_prev + 1:
                lengths_ok = False
            pairs.add((phi_prev, phi_next))
            phi_prev, len_prev = phi_next, len(dia)
            st.column = col + [s]
            st.diagonal = dia
            st.length += 1
            prev = s
    return sorted(pairs), lengths_ok


def class_rows(arm: str, dim: int, K: int, bound_states):
    """Return (A_ub rows for -phi.z <= 0, A_eq rows, z bounds)."""
    if arm == "arm1":
        return np.zeros((0, dim)), np.zeros((0, dim)), (0.0, None)
    B = -np.array(bound_states, dtype=float) if bound_states else np.zeros((0, dim))
    E = np.zeros((K + 1, dim))
    for k in range(K + 1):
        E[k, 4 * k : 4 * k + 4] = 1.0
    return B, E, (None, None)


def stage_lp(D, arm, dim, K, bound_states):
    m = len(D)
    B, E, zb = class_rows(arm, dim, K, bound_states)
    nb = B.shape[0]
    A_ub = np.zeros((m + nb, dim + m))
    A_ub[:m, :dim] = D
    A_ub[:m, dim:] = np.eye(m)
    A_ub[m:, :dim] = B
    A_eq = np.hstack([E, np.zeros((E.shape[0], m))]) if E.shape[0] else None
    b_eq = np.zeros(E.shape[0]) if E.shape[0] else None
    lo = zb[0]
    bounds = [(lo if lo is not None else -1e4, 1e4)] * dim + [(0.0, 1.0)] * m
    res = linprog(
        np.concatenate([np.zeros(dim), -np.ones(m)]),
        A_ub=A_ub, b_ub=np.zeros(m + nb), A_eq=A_eq, b_eq=b_eq,
        bounds=bounds, method="highs",
    )
    assert res.success, res.message
    return [i for i in range(m) if res.x[dim + i] > 0.5]


def integer_component(D, strict, arm, dim, K, bound_states, cap=10**6):
    m = len(D)
    B, E, zb = class_rows(arm, dim, K, bound_states)
    rhs = np.array([-1.0 if i in strict else 0.0 for i in range(m)])
    A_ub = np.vstack([D, B])
    b_ub = np.concatenate([rhs, np.zeros(B.shape[0])])
    lo = 0.0 if zb[0] is not None else -float(cap)
    res = linprog(
        np.zeros(dim), A_ub=A_ub, b_ub=b_ub,
        A_eq=E if E.shape[0] else None, b_eq=np.zeros(E.shape[0]) if E.shape[0] else None,
        bounds=[(lo, float(cap))] * dim, integrality=np.ones(dim), method="highs",
        options={"time_limit": 300},
    )
    if not res.success:
        return None
    return [int(round(v)) for v in res.x]


def integer_witness(D, arm, dim, K, bound_states, cap=10**5):
    """y >= 1 on every row, exact aggregate condition of the class."""
    m = len(D)
    if arm == "arm1":
        res = linprog(
            np.ones(m), A_ub=-D.T, b_ub=np.zeros(dim),
            bounds=[(1.0, float(cap))] * m, integrality=np.ones(m), method="highs",
            options={"time_limit": 300},
        )
        if not res.success:
            return None
        return {"y": [int(round(v)) for v in res.x]}
    S = np.array(bound_states, dtype=float)
    nu = len(bound_states)
    E = np.zeros((K + 1, dim))
    for k in range(K + 1):
        E[k, 4 * k : 4 * k + 4] = 1.0
    A_eq = np.hstack([D.T, -S.T, E.T])
    res = linprog(
        np.concatenate([np.ones(m), np.zeros(nu + K + 1)]),
        A_eq=A_eq, b_eq=np.zeros(dim),
        bounds=[(1.0, float(cap))] * m + [(0.0, float(cap))] * nu
        + [(-float(cap), float(cap))] * (K + 1),
        integrality=np.ones(m + nu + K + 1), method="highs",
        options={"time_limit": 300},
    )
    if not res.success:
        return None
    x = [int(round(v)) for v in res.x]
    return {"y": x[:m], "u": x[m : m + nu], "v": x[m + nu :]}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def run(n, c, K, arm, conv):
    dim = 4 * K + 4
    pairs, lengths_ok = survivor_pairs(n, c, n + 4, K)
    all_states = sorted({p for e in pairs for p in e})
    diff = [tuple(b - a for a, b in zip(s, t)) for s, t in pairs]
    live = list(range(len(pairs)))
    stages = []
    while True:
        if conv == "A":
            bound = all_states
        else:
            bound = sorted({pairs[i][0] for i in live})
        D = np.array([diff[i] for i in live], dtype=float)
        strict_local = stage_lp(D, arm, dim, K, bound)
        if not strict_local:
            break
        z = integer_component(D, set(strict_local), arm, dim, K, bound)
        assert z is not None, "no integer component for an LP-strict set"
        # exact check
        ok = all(dot(diff[live[i]], z) <= (-1 if i in set(strict_local) else 0)
                 for i in range(len(live)))
        ok &= all(dot(s, z) >= 0 for s in bound) if arm == "arm4" else all(v >= 0 for v in z)
        if arm == "arm4":
            ok &= all(sum(z[4 * k : 4 * k + 4]) == 0 for k in range(K + 1))
        assert ok, "integer component failed exact check"
        removed = [live[i] for i in strict_local]
        stages.append({"removed": len(removed), "remaining": len(live) - len(removed),
                       "bound_states": len(bound), "z": z})
        sset = set(strict_local)
        live = [live[i] for i in range(len(live)) if i not in sset]
        if not live:
            break
    out = {"n": n, "c": c, "K": K, "arm": arm, "conv": conv, "edges": len(pairs),
           "states": len(all_states), "lengths_strictly_increase": lengths_ok,
           "stages": stages, "residual": len(live)}
    if live:
        bound = all_states if conv == "A" else sorted({pairs[i][0] for i in live})
        D = np.array([diff[i] for i in live], dtype=float)
        w = integer_witness(D, arm, dim, K, bound)
        if w is None:
            out["witness"] = None
        else:
            y = w["y"]
            agg = [sum(y[i] * diff[live[i]][j] for i in range(len(live))) for j in range(dim)]
            if arm == "arm1":
                ok = all(v >= 1 for v in y) and all(a >= 0 for a in agg)
            else:
                for uj, s in zip(w["u"], bound):
                    for j in range(dim):
                        agg[j] -= uj * s[j]
                for k, vk in enumerate(w["v"]):
                    for j in range(4 * k, 4 * k + 4):
                        agg[j] += vk
                ok = (all(v >= 1 for v in y) and all(u >= 0 for u in w["u"])
                      and all(a == 0 for a in agg))
            w["verified_exact"] = ok
            out["witness"] = w
        out["residual_pairs"] = [[list(pairs[i][0]), list(pairs[i][1])] for i in live]
        out["bound_states_used"] = [list(s) for s in bound] if arm == "arm4" else []
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, nargs="+", default=[10, 12, 14])
    ap.add_argument("--K", type=int, nargs="+", default=[0, 8, 40])
    ap.add_argument("--arms", nargs="+", default=["arm1", "arm4"])
    ap.add_argument("--convs", nargs="+", default=["A", "B"])
    ap.add_argument("--out", default=str(HERE / "rw-lex.json"))
    args = ap.parse_args()
    results = []
    for n in args.n:
        for c in (2, 3):
            for K in args.K:
                for arm in args.arms:
                    for conv in args.convs:
                        if arm == "arm1" and conv == "B":
                            continue  # arm1 has no lower-bound rows: A == B
                        t0 = time.time()
                        r = run(n, c, K, arm, conv)
                        w = r.get("witness")
                        print(f"n={n} c={c} K={K} {arm} conv={conv} edges={r['edges']} "
                              f"stages={[s['removed'] for s in r['stages']]} residual={r['residual']} "
                              f"witness={'none' if not r['residual'] else (w and w['verified_exact'])} "
                              f"len+1={r['lengths_strictly_increase']} [{time.time()-t0:.1f}s]",
                              flush=True)
                        results.append(r)
                        Path(args.out).write_text(json.dumps(results))


if __name__ == "__main__":
    main()
