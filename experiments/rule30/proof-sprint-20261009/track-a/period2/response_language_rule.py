"""Exact prefix language of the driven right half-line's response for any left-permutive rule with a pin (addendum 5).

A rule f(l, c, r) = l XOR g(c, r) under the alternating drive c(t) = (t + F) mod 2 fixes column -1 by
x_(-1)(t) = c(t+1) XOR g(c(t), x_1(t)). When g(c*, .) is the one non-constant section of g, the times with c(t) = c*
couple column -1 to column 1 and the others pin it; the response is h(s) = x_1(2s + R) with R = (c* + F) mod 2 (Rule 30:
c* = 0, R = F; Rule 120: c* = 1, R = 1 - F). P_n = { h_R(0..n-1) : R finite } is decided inside the self-contained cone
triangle of positions 1 .. 2n-1+R exactly as in response_language_sat.py (one incremental CaDiCaL instance, clauses from
the rule's truth table, prefix assumptions on x_1(2q+R), models mark their whole branch realised), without a forbidden-word
skip, so every non-realised extension is one UNSAT answer. Writes logs/response_language_sat_r{rule}_n{nmax}_f{F}.json in
the format of response_language_sat.py plus the fields rule and response_parity. For rule 30 the output equals that
script's. Usage: response_language_rule.py rule nmax phase [seconds]"""
import sys, os, json, time, math
from pysat.solvers import Cadical153
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import truth_table

rule, nmax, F = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
budget = float(sys.argv[4]) if len(sys.argv) > 4 else 1e9
tt = truth_table(rule)
assert all(tt[(1, c, r)] != tt[(0, c, r)] for c in (0, 1) for r in (0, 1)), "rule is not left-permutive"
g = {(c, r): tt[(0, c, r)] for c in (0, 1) for r in (0, 1)}
nonconst = [c for c in (0, 1) if g[(c, 0)] != g[(c, 1)]]
assert len(nonconst) == 1, f"rule {rule} has no pin structure under the alternating drive: non-constant sections {nonconst}"
cstar = nonconst[0]; R = (cstar + F) % 2
TAG = f"r{rule}_n{nmax}_f{F}"
N = 2 * nmax - 1 + R
var = {}; nv = 0
for t in range(2 * nmax - 1 + R):
    for i in range(1, N - t + 1):
        nv += 1; var[(t, i)] = nv
s = Cadical153(); ncl = 0
def lit(t, i):
    if i == 0: return ("const", (t + F) % 2)
    return var.get((t, i), ("const", 0))
for t in range(2 * nmax - 2 + R):
    for i in range(1, N - t):
        o = var[(t + 1, i)]
        trip = [lit(t, i - 1), lit(t, i), lit(t, i + 1)]
        for (a, b, d), v in tt.items():
            clause, dead = [], False
            for x, val in zip(trip, (a, b, d)):
                if isinstance(x, tuple):
                    if x[1] != val: dead = True; break
                    continue
                clause.append(-x if val else x)
            if dead: continue
            clause.append(o if v else -o); s.add_clause(clause); ncl += 1
for t in range(2 * nmax - 2 + R):
    for i in range(1, N - t): assert (t, i + 1) in var, (t, i)
print(f"rule {rule} nmax={nmax} phase={F} response parity R={R} (c*={cstar}): triangle {nv} cells, {ncl} clauses", flush=True)
hvar = [var[(2 * q + R, 1)] for q in range(nmax)]
t0 = time.time()
P = [set([()])]; realised = set([()]); forbidden_min = []
calls = {"sat": 0, "unsat": 0, "skip11": 0, "model": 0}; stats = []
for n in range(1, nmax + 1):
    cur = set()
    for u in P[n - 1]:
        for b in (0, 1):
            w = u + (b,)
            if w in realised: cur.add(w); continue
            if time.time() - t0 > budget: print("BUDGET EXHAUSTED at level", n, flush=True); sys.exit(1)
            if s.solve(assumptions=[hvar[q] if c else -hvar[q] for q, c in enumerate(w)]):
                calls["sat"] += 1
                m = set(v for v in s.get_model() if v > 0)
                full = tuple(1 if hv in m else 0 for hv in hvar); assert full[:n] == w
                for q in range(n, nmax + 1): realised.add(full[:q])
                calls["model"] += 1; cur.add(w)
            else: calls["unsat"] += 1
    P.append(cur)
    mf = []
    if n >= 2:
        for u in P[n - 1]:
            for b in (0, 1):
                w = u + (b,)
                if w not in cur and w[1:] in P[n - 1]: mf.append(w)
    forbidden_min.extend((n, "".join(map(str, w))) for w in sorted(mf))
    rate = math.log2(len(cur) / len(P[n - 1]))
    stats.append(dict(n=n, count=len(cur), log2_over_n=round(math.log2(len(cur)) / n, 4), log2_ratio=round(rate, 4),
                      min_forbidden=len(mf), calls=dict(calls), seconds=round(time.time() - t0, 1)))
    print(f"n={n:3d} |P_n|={len(cur):7d} log2|P_n|/n={math.log2(len(cur))/n:.4f} log2 ratio={rate:.4f} "
          f"minimal forbidden of length n: {len(mf)} calls sat/unsat={calls['sat']}/{calls['unsat']} {time.time()-t0:.0f}s", flush=True)
out = dict(nmax=nmax, rule=rule, phase=F, response_parity=R, stats=stats, calls=calls, minimal_forbidden=forbidden_min,
           P={str(n): ["".join(map(str, w)) for w in sorted(P[n])] for n in range(1, nmax + 1)})
json.dump(out, open(os.path.join(HERE, "logs", f"response_language_sat_{TAG}.json"), "w"))
print(f"minimal forbidden words ({len(forbidden_min)}):")
for n, w in forbidden_min: print(f"  {n:3d} {w}")
print("done", round(time.time() - t0, 1), "s")
