#!/usr/bin/env python3
"""SAT (order-encoded) search for arctic and tropical matrix ranks with simulation matrices.

Usage:
  uv run --offline --no-project -p 3.13 --with python-sat python -B arctic_sat.py \
      DUAL arctic|tropical DIM BOUND [--xbound XB] [--k K] [--domain image|image2|LP]
      [--timeout S] [--out FILE]

Same conditions as matrix_search.py (proved sufficient in RESULTS.md section 2):
  arctic (max,+), entries of M, alpha, beta in {-inf} u [0, BOUND], X_p in {-inf} u [-XB, XB]:
    M(e) X_p' <= X_p M(s) on product edges; beta <= X_p beta at accepting p;
    alpha M(P_d) X_p0 <= alpha - 1 (finite coordinates; -inf coordinates stay -inf);
    M(s)[0][0], alpha[0], beta[0] finite (hence Phi >= 0).
  tropical (min,+), entries in [0, BOUND] u {+inf}: the same inequalities read in (min,+); encoded as
    arctic over negated values with every inequality reversed.
Each integer variable x is order encoded by literals [x >= t]; the bottom literal is "finite".
Verdicts: SAT (certificate written; it must still pass verify.py), UNSAT (bounded solver negative for
these entry ranges), UNKNOWN (time limit).
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from pathlib import Path

from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import duals  # noqa: E402


class Enc:
    def __init__(self):
        self.nv = 0
        self.clauses = []

    def new(self):
        self.nv += 1
        return self.nv

    def add(self, c):
        self.clauses.append(c)


class OInt:
    """Order-encoded value in {-inf} u [lo, hi]; lit(t) = [x >= t]."""

    def __init__(self, enc: Enc, lo: int, hi: int, finite: bool = False):
        self.lo, self.hi = lo, hi
        self.bits = {t: enc.new() for t in range(lo, hi + 1)}
        for t in range(lo, hi):
            enc.add([-self.bits[t + 1], self.bits[t]])
        if finite:
            enc.add([self.bits[lo]])

    def ge(self, t):
        """literal for [x >= t]; True/False constants as None/0 sentinels."""
        if t <= self.lo:
            return self.bits[self.lo]  # finite
        if t > self.hi:
            return False
        return self.bits[t]

    def value(self, model_set):
        if self.bits[self.lo] not in model_set:
            return None
        v = self.lo
        for t in range(self.lo, self.hi + 1):
            if self.bits[t] in model_set:
                v = t
        return v


def term_ge(enc, a: OInt, b: OInt, t: int):
    """List of (lit_a, lit_b) pairs whose conjunction is equivalent to a+b >= t (both finite)."""
    pairs = []
    for i in range(a.lo, a.hi + 1):
        j = t - i
        if j > b.hi:
            continue
        la = a.bits[i]
        lb = b.ge(max(j, b.lo))
        # a >= i and b >= max(j, b.lo): covers a+b >= t when i is the exact a value bound
        pairs.append((la, lb))
    return pairs


def sum_range(a: OInt, b: OInt):
    return a.lo + b.lo, a.hi + b.hi


def max_upper_var(enc, terms, lo, hi):
    """New OInt r in {-inf} u [lo,hi] with r <= max(terms): [r>=t] -> OR_k [a_k+b_k >= t]."""
    r = OInt(enc, lo, hi)
    for t in range(lo, hi + 1):
        alts = []
        for (a, b) in terms:
            for (la, lb) in term_ge(enc, a, b, t):
                x = enc.new()
                enc.add([-x, la])
                enc.add([-x, lb])
                alts.append(x)
        enc.add([-r.bits[t]] + alts)
    return r


def terms_le_var(enc, terms, r: OInt):
    """every term a+b <= r (with -inf <= anything)."""
    for (a, b) in terms:
        for i in range(a.lo, a.hi + 1):
            for j in range(b.lo, b.hi + 1):
                # a>=i and b>=j minimal witnesses for a+b >= i+j
                t = i + j
                if i != a.lo and j != b.lo:
                    pass
                lit_r = r.ge(t) if t <= r.hi else False
                if lit_r is False:
                    enc.add([-a.bits[i], -b.bits[j]])
                else:
                    enc.add([-a.bits[i], -b.bits[j], lit_r])


def exact_max_var(enc, terms, lo, hi):
    r = max_upper_var(enc, terms, lo, hi)
    terms_le_var(enc, terms, r)
    return r


def le_max(enc, lhs_terms, rhs_terms):
    """max(lhs) <= max(rhs) over (a,b) sum terms."""
    if not lhs_terms:
        return
    los = [sum_range(a, b) for a, b in rhs_terms + lhs_terms]
    lo = min(x for x, _ in los)
    hi = max(y for _, y in los)
    r = max_upper_var(enc, rhs_terms, lo, hi)
    terms_le_var(enc, lhs_terms, r)


def build(prob, semiring, d, bound, xbound):
    """prob: duals.RankProblem (alphabet, nstates, edges (p, s, emit, p2), starts (prefix, p0), accepting,
    zero_invariant)."""
    enc = Enc()
    trop = semiring == "tropical"
    # arctic values; tropical values are negated: entries in [-bound, 0], X in [-xbound, xbound]
    mlo, mhi = (-bound, 0) if trop else (0, bound)
    zero = OInt(enc, 0, 0, finite=True)
    M = [[[OInt(enc, mlo, mhi, finite=(i == 0 and j == 0)) for j in range(d)] for i in range(d)]
         for _ in range(prob.alphabet)]
    alpha = [OInt(enc, mlo, mhi, finite=(i == 0)) for i in range(d)]
    beta = [OInt(enc, mlo, mhi, finite=(i == 0)) for i in range(d)]
    X = [[[OInt(enc, -xbound, xbound) for j in range(d)] for i in range(d)] for _ in range(prob.nstates)]

    def le(lhs, rhs):
        if trop:
            le_max(enc, rhs, lhs)
        else:
            le_max(enc, lhs, rhs)

    for (p, a, emit, p2) in prob.edges:
        for i in range(d):
            for j in range(d):
                if len(emit) == 0:
                    lhs = [(X[p2][i][j], zero)]
                elif len(emit) == 1:
                    lhs = [(M[emit[0]][i][l], X[p2][l][j]) for l in range(d)]
                else:
                    raise ValueError("edges emit at most one letter")
                rhs = [(X[p][i][l], M[a][l][j]) for l in range(d)]
                le(lhs, rhs)
    for p in prob.accepting:
        for i in range(d):
            lhs = [(beta[i], zero)]
            rhs = [(X[p][i][l], beta[l]) for l in range(d)]
            le(lhs, rhs)
    if prob.zero_invariant:
        for i in range(d):
            m0b = [(M[0][i][l], beta[l]) for l in range(d)]
            le(m0b, [(beta[i], zero)])
            le([(beta[i], zero)], m0b)
    cache = {}
    for P, p0 in prob.starts:
        if P not in cache:
            v = alpha
            for letter in P:
                v = [exact_max_var(enc, [(v[i], M[letter][i][j]) for i in range(d)],
                                   min(v[i].lo for i in range(d)) + mlo, max(v[i].hi for i in range(d)) + mhi)
                     for j in range(d)]
            cache[P] = v
        v = cache[P]
        for j in range(d):
            terms = [(v[i], X[p0][i][j]) for i in range(d)]
            if not trop:
                # every term + 1 <= alpha_j ; alpha_j = -inf forces terms -inf
                for (a, b) in terms:
                    for ia in range(a.lo, a.hi + 1):
                        for ib in range(b.lo, b.hi + 1):
                            t = ia + ib + 1
                            lit = alpha[j].ge(t) if t <= alpha[j].hi else False
                            if lit is False:
                                enc.add([-a.bits[ia], -b.bits[ib]])
                            else:
                                enc.add([-a.bits[ia], -b.bits[ib], lit])
            else:
                # negated tropical: alpha'_j finite -> max(terms) >= alpha'_j + 1
                lo = min(a.lo + b.lo for a, b in terms)
                hi = max(a.hi + b.hi for a, b in terms)
                r = max_upper_var(enc, terms, lo, hi)
                for t in range(alpha[j].lo, alpha[j].hi + 1):
                    lit = r.ge(t + 1) if t + 1 <= r.hi else False
                    if t + 1 < r.lo:
                        lit = r.bits[r.lo]
                    if lit is False:
                        enc.add([-alpha[j].bits[t]])
                    else:
                        enc.add([-alpha[j].bits[t], lit])
    return enc, M, alpha, beta, X


def solve(enc, timeout):
    s = Cadical195(bootstrap_with=enc.clauses)
    timer = threading.Timer(timeout, s.interrupt)
    timer.start()
    try:
        res = s.solve_limited(expect_interrupt=True)
    finally:
        timer.cancel()
    model = s.get_model() if res else None
    s.delete()
    return res, model


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dual")
    ap.add_argument("semiring", choices=["arctic", "tropical"])
    ap.add_argument("dim", type=int)
    ap.add_argument("bound", type=int)
    ap.add_argument("--xbound", type=int, default=None)
    ap.add_argument("--k", type=int, default=1)
    ap.add_argument("--steps", action="store_true", help="require Phi(D^k u) <= Phi(u) - 1 instead of lookahead")
    ap.add_argument("--domain", default="image")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    prob = duals.get_problem(args.dual, args.domain, args.k, args.steps)
    xb = args.xbound if args.xbound is not None else args.bound * (args.dim + 2)
    t0 = time.time()
    enc, M, alpha, beta, X = build(prob, args.semiring, args.dim, args.bound, xb)
    t1 = time.time()
    res, model = solve(enc, args.timeout)
    verdict = {True: "sat", False: "unsat", None: "unknown"}[res]
    out = {"dual": args.dual, "semiring": args.semiring, "dim": args.dim, "bound": args.bound, "xbound": xb,
           "k": args.k, "steps": args.steps, "domain": args.domain, "domain_states": prob.domain_states,
           "product_states": prob.nstates, "product_edges": len(prob.edges), "vars": enc.nv,
           "clauses": len(enc.clauses), "encode_seconds": round(t1 - t0, 1),
           "solve_seconds": round(time.time() - t1, 1), "result": verdict, "solver": "CaDiCaL 1.9.5 (pysat)"}
    if res:
        ms = {l for l in model if l > 0}
        sign = -1 if args.semiring == "tropical" else 1

        def val(x):
            v = x.value(ms)
            return None if v is None else sign * v
        out["certificate"] = {
            "M": [[[val(x) for x in row] for row in Ma] for Ma in M],
            "alpha": [val(x) for x in alpha], "beta": [val(x) for x in beta],
            "X": [[[val(x) for x in row] for row in Xp] for Xp in X]}
        out["problem"] = prob.to_json()
    print(json.dumps({k: v for k, v in out.items() if k not in ("certificate", "problem")}))
    if res:
        c = out["certificate"]
        print("M =", c["M"], "alpha =", c["alpha"], "beta =", c["beta"])
    if args.out:
        Path(args.out).write_text(json.dumps(out) + "\n")


if __name__ == "__main__":
    main()
