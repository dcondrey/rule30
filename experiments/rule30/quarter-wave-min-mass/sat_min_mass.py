#!/usr/bin/env python3
"""SAT formulation of M(n): n-step right-front circuit + cardinality bound.

Variables x(t,j), 0<=t<=n, 0<=j<n, for E_j(t). Constraints:
  x(t+1,j) = x(t,j) XOR (x(t,j-1) OR x(t,j-2))   (Tseitin; E_{-1}=E_{-2}=0)
  x(n,j) = [j%4==0] for even j < n               (full coherence)
  sum_j x(0,j) <= k                              (incremental ITotalizer)
Solves for k = lo, lo+1, ... with CaDiCaL 1.9.5 under assumptions; the first
SAT k is M(n) and every smaller k is UNSAT (solver-reported, no DRAT check).
Usage: sat_min_mass.py n [k_lo]   -> prints one JSON line.
"""
import json, sys, time
from pysat.card import ITotalizer
from pysat.solvers import Solver

def build(n):
    idx = {}
    cnt = [0]
    def v(t, j):
        key = (t, j)
        if key not in idx:
            cnt[0] += 1; idx[key] = cnt[0]
        return idx[key]
    clauses = []
    for t in range(n + 1):
        for j in range(n):
            v(t, j)
    for t in range(n):
        for j in range(n):
            a, y = v(t, j), v(t + 1, j)
            ins = [v(t, j - d) for d in (1, 2) if j - d >= 0]
            if not ins:
                clauses += [[-y, a], [y, -a]]
                continue
            if len(ins) == 1:
                o = ins[0]
            else:
                cnt[0] += 1; o = cnt[0]
                b, c = ins
                clauses += [[-b, o], [-c, o], [-o, b, c]]
            clauses += [[-y, a, o], [-y, -a, -o], [y, -a, o], [y, a, -o]]
    for j in range(0, n, 2):
        clauses.append([v(n, j)] if j % 4 == 0 else [-v(n, j)])
    clauses.append([v(0, 0)])
    if n >= 5:
        clauses.append([v(0, 2)])  # implied: E_2 alternates each step
    return [v(0, j) for j in range(n)], clauses, cnt[0]

def main():
    n = int(sys.argv[1]); lo = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    t0 = time.time()
    init, clauses, top = build(n)
    tot = ITotalizer(lits=init, ubound=n, top_id=top)
    s = Solver(name="cadical195", bootstrap_with=clauses + tot.cnf.clauses)
    steps = []
    k = lo
    while True:
        t1 = time.time()
        sat = s.solve(assumptions=[-tot.rhs[k]]) if k < n else s.solve()
        steps.append({"k": k, "sat": sat, "seconds": round(time.time() - t1, 3)})
        if sat:
            model = set(l for l in s.get_model() if l > 0)
            ex = "".join("1" if init[j] in model else "0" for j in range(n))
            break
        k += 1
    print(json.dumps({"n": n, "M": k, "k_lo": lo, "example_depth_order": ex,
                      "steps": steps, "vars": s.nof_vars(), "clauses": s.nof_clauses(),
                      "seconds": round(time.time() - t0, 3)}), flush=True)

if __name__ == "__main__":
    main()
