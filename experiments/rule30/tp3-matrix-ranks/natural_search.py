#!/usr/bin/env python3
"""Class (c): natural (N,+,x) matrix ranks with simulation matrices, by bit-vector SMT.

Usage:
  uv run --offline --no-project -p 3.13 --with z3-solver python -B natural_search.py \
      DUAL DIM BOUND [--xbound XB] [--k K] [--domain image|image2|LP] [--timeout S] [--out FILE]

Phi(u) = alpha^T M(u_1) ... M(u_n) beta, all entries nonnegative integers; M, alpha, beta in [0, BOUND],
simulation matrices X_p in [0, XB] (default 2*BOUND+1).  Conditions (RESULTS.md section 2):
  M(e) X_p' <= X_p M(s) on product edges;  beta <= X_p beta at accepting p;
  alpha^T M(P_d) X_p0 <= alpha^T - (1,0,...,0);  M(s)[0][0] >= 1, beta[0] >= 1.
Arithmetic is done in bit-vectors wide enough that no intermediate value can overflow.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import duals  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dual")
    ap.add_argument("dim", type=int)
    ap.add_argument("bound", type=int)
    ap.add_argument("--xbound", type=int, default=None)
    ap.add_argument("--k", type=int, default=1)
    ap.add_argument("--domain", default="image")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    spec = duals.get_spec(args.dual)
    domain = duals.get_domain(spec, args.domain)
    g = duals.build_product(spec, domain, args.k)
    d, B = args.dim, args.bound
    XB = args.xbound if args.xbound is not None else 2 * B + 1
    # widest value: alpha M M M X summed: d^4 * B^4 * XB
    W = (d ** 4 * max(B, 1) ** 4 * max(XB, 1) + 2).bit_length() + 1
    s = z3.SolverFor("QF_BV")

    def var(name, hi):
        v = z3.BitVec(name, W)
        s.add(z3.ULE(v, hi))
        return v

    t0 = time.time()
    M = [[[var(f"M{a}_{i}{j}", B) for j in range(d)] for i in range(d)] for a in range(3)]
    alpha = [var(f"al{i}", B) for i in range(d)]
    beta = [var(f"be{i}", B) for i in range(d)]
    X = [[[var(f"X{p}_{i}{j}", XB) for j in range(d)] for i in range(d)] for p in range(len(g.states))]
    for a in range(3):
        s.add(z3.UGE(M[a][0][0], 1))
    s.add(z3.UGE(beta[0], 1))

    def mm(A, Bm):
        return [[sum(A[i][l] * Bm[l][j] for l in range(d)) for j in range(d)] for i in range(len(A))]

    for (p, a, e, p2) in g.edges:
        L = mm(M[e], X[p2])
        R = mm(X[p], M[a])
        for i in range(d):
            for j in range(d):
                s.add(z3.ULE(L[i][j], R[i][j]))
    for p in g.accepting:
        for i in range(d):
            s.add(z3.ULE(beta[i], sum(X[p][i][l] * beta[l] for l in range(d))))
    for branches, p0 in g.starts:
        v = [alpha]
        for letter in spec.prefixes[branches[0]]:
            v = mm(v, M[letter])
        v = mm(v, X[p0])[0]
        for j in range(d):
            s.add(z3.ULE(v[j] + (1 if j == 0 else 0), alpha[j]))
    s.set("timeout", args.timeout * 1000)
    res = s.check()
    out = {"dual": spec.name, "semiring": "natural", "dim": d, "bound": B, "xbound": XB, "bits": W,
           "k": args.k, "domain": args.domain, "product_states": len(g.states), "product_edges": len(g.edges),
           "result": str(res), "seconds": round(time.time() - t0, 1), "solver": "z3 " + z3.get_version_string()}
    if res == z3.sat:
        mdl = s.model()
        ev = lambda x: mdl.eval(x, model_completion=True).as_long()  # noqa: E731
        out["certificate"] = {"M": [[[ev(x) for x in r] for r in Ma] for Ma in M],
                              "alpha": [ev(x) for x in alpha], "beta": [ev(x) for x in beta],
                              "X": [[[ev(x) for x in r] for r in Xp] for Xp in X]}
        out["product"] = {"states": [list(st) for st in g.states], "edges": g.edges,
                          "starts": [[list(b), p] for b, p in g.starts], "accepting": sorted(g.accepting)}
    print(json.dumps({k: v for k, v in out.items() if k not in ("certificate", "product")}))
    if res == z3.sat:
        c = out["certificate"]
        print("M =", c["M"], "alpha =", c["alpha"], "beta =", c["beta"])
    if args.out:
        Path(args.out).write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
