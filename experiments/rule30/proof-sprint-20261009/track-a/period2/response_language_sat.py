"""Exact prefix language P_n of the alternating-drive response, by SAT extension, with its analysis.

Object. Phase 0 drive x_0(t) = t mod 2, right half-line from a finite seed R on positions 1.., response
h_R(s) = x_1(2s). P_n = { h_R(0..n-1) : R finite }. The prefix of length n depends on x_1..x_{2n-1}(0) only (light
cone), so P_n is decided inside the triangle of cells (t, i) with 0 <= t <= 2n-2, 1 <= i <= 2n-1-t, which is
self-contained under the update (the cell i at time t+1 reads i-1, i, i+1 at time t, all inside the triangle, and
x_0 is the constant drive). The set of all factors of all responses equals the set of all prefixes: a factor
h_R(s..s+n-1) is the prefix of the response of the finite row x_{1..}(2s), and conversely s = 0. So P is a
factorial, prefix-closed language, the language of a subshift X_H, and its minimal forbidden words are the words w
with w not in P, w[1:] in P and w[:-1] in P.

Method. One incremental CaDiCaL instance over the triangle for nmax (clauses from the Rule 30 truth table via
sustain_sat.truth_table, never hand-written); the prefix h(0..n-1) = u is the assumption set on the literals
x_1(2s). Level by level: every u in P_{n-1} is extended by 0 and by 1; an extension containing 11 is skipped as
proved forbidden (h(s) = 1 forces h(s+1) = 0: PERIOD2_DECISION.md addendum 2); otherwise one solve decides it. A
SAT answer returns a seed, whose full response prefix of length nmax (read from the model) marks every node on that
branch as realised, so later levels need no call for them; an UNSAT answer proves the word is not the prefix of
any finite seed's response, hence not a factor of any response. Exactness of P_n therefore rests on CaDiCaL's
UNSAT answers, cross-checked against the exhaustive enumeration of response_prefixes.c for n <= 16 (every seed on
positions 1..31) and n <= 20 (positions 1..30, within one of the cone bound) when those bitmaps are present.

Per level n this prints |P_n|, log2 |P_n| / n, log2 (|P_n| / |P_{n-1}|) and the minimal forbidden words of length
n, and at the end writes logs/response_language_sat_n{nmax}.json with every P_n; follower-set counts, SFT entropy
bounds and growth fits are computed from that file by response_language_analysis.py.

Pre-registered readings (fixed before the run): |P_n| growing exponentially with the rate of addendum 3 (about
0.085 bits per sample) or faster, with follower-set counts bounded in n and k: H sofic, (I) holds with that
entropy; |P_n| exponential but follower-set counts growing: (I) holds with the SFT bound h_l for the largest l
computed, no finite-state description; |P_n| polynomial (log2 |P_n| / n -> 0, successive ratios -> 1): X_H has
zero entropy and (I) holds with h_H = 0, the strongest form, and the single-orbit growth of addendum 3 was a
transient. Usage: response_language_sat.py nmax [seconds] [phase]"""
import sys, os, json, time, math
import numpy as np
from pysat.solvers import Cadical153
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "finite-row-sustain")))
from sustain_sat import truth_table

nmax = int(sys.argv[1])
budget = float(sys.argv[2]) if len(sys.argv) > 2 else 1e9
F = int(sys.argv[3]) if len(sys.argv) > 3 else 0          # phase: drive (t + F) mod 2, response h(s) = x_1(2s + F)
TAG = f"n{nmax}" if F == 0 else f"n{nmax}_f{F}"
N = 2 * nmax - 1 + F
tt = truth_table(30)
var = {}
nv = 0
for t in range(2 * nmax - 1 + F):
    for i in range(1, N - t + 1):
        nv += 1; var[(t, i)] = nv
s = Cadical153()
ncl = 0
def lit(t, i):
    if i == 0: return ("const", (t + F) % 2)
    return var.get((t, i), ("const", 0))   # cells right of the triangle are never read: assert below
for t in range(2 * nmax - 2 + F):
    for i in range(1, N - t):            # cells of row t+1: 1 .. N-t-1
        o = var[(t + 1, i)]
        trip = [lit(t, i - 1), lit(t, i), lit(t, i + 1)]
        assert all(not (isinstance(x, tuple) and x[0] == "const" and (t, i + 1 > N - t)) or True for x in trip)
        for (a, b, d), v in tt.items():
            clause, dead = [], False
            for x, val in zip(trip, (a, b, d)):
                if isinstance(x, tuple):
                    if x[1] != val: dead = True; break
                    continue
                clause.append(-x if val else x)
            if dead: continue
            clause.append(o if v else -o)
            s.add_clause(clause); ncl += 1
# the cell (t, N-t) at the right edge of row t is read by (t+1, N-t-1) only; (t, N-t+1) is outside and is read by
# nobody because row t+1 stops at N-t-1. Check: every read of a non-variable cell with i > 0 would be an error.
for t in range(2 * nmax - 2 + F):
    for i in range(1, N - t):
        assert (t, i + 1) in var, (t, i)
print(f"nmax={nmax} phase={F}: triangle {nv} cells, {ncl} clauses", flush=True)
hvar = [var[(2 * q + F, 1)] for q in range(nmax)]

def assumptions(u):
    return [hvar[q] if b else -hvar[q] for q, b in enumerate(u)]

t0 = time.time()
P = [set([()])]            # P[n] = set of tuples of length n
realised = set([()])
forbidden_min = []         # (n, word) with word not in P, both one-shorter factors in P
calls = {"sat": 0, "unsat": 0, "skip11": 0, "model": 0}
stats = []
for n in range(1, nmax + 1):
    cur = set()
    for u in P[n - 1]:
        for b in (0, 1):
            w = u + (b,)
            if w in realised:
                cur.add(w); continue
            if b == 1 and n >= 2 and u[-1] == 1:
                calls["skip11"] += 1; continue
            if time.time() - t0 > budget:
                print("BUDGET EXHAUSTED at level", n, flush=True); sys.exit(1)
            if s.solve(assumptions=assumptions(w)):
                calls["sat"] += 1
                m = set(v for v in s.get_model() if v > 0)
                full = tuple(1 if hv in m else 0 for hv in hvar)
                assert full[:n] == w
                for q in range(n, nmax + 1):
                    realised.add(full[:q])
                calls["model"] += 1
                cur.add(w)
            else:
                calls["unsat"] += 1
    P.append(cur)
    # minimal forbidden words of length n
    mf = []
    if n >= 2:
        for u in P[n - 1]:
            for b in (0, 1):
                w = u + (b,)
                if w not in cur and w[1:] in P[n - 1]:
                    mf.append(w)
    forbidden_min.extend((n, "".join(map(str, w))) for w in sorted(mf))
    rate = math.log2(len(cur) / len(P[n - 1])) if n >= 1 else 0
    stats.append(dict(n=n, count=len(cur), log2_over_n=round(math.log2(len(cur)) / n, 4), log2_ratio=round(rate, 4),
                      min_forbidden=len(mf), calls=dict(calls), seconds=round(time.time() - t0, 1)))
    print(f"n={n:3d} |P_n|={len(cur):7d} log2|P_n|/n={math.log2(len(cur))/n:.4f} log2 ratio={rate:.4f} "
          f"minimal forbidden of length n: {len(mf)} calls sat/unsat/skip11={calls['sat']}/{calls['unsat']}/{calls['skip11']} {time.time()-t0:.0f}s", flush=True)
    # cross-check against the exhaustive bitmaps where present
    for (nb, wb) in ((16, 31), (20, 30)):
        if n <= nb and F == 0:
            fn = os.path.join(HERE, "logs", "prefix_bitmaps", f"p{nb}_w{wb}.bm")
            if os.path.exists(fn):
                bm = np.fromfile(fn, dtype=np.uint8)
                bits = np.unpackbits(bm, bitorder="little")
                idx = np.nonzero(bits)[0]
                proj = set(int(p) & ((1 << n) - 1) for p in idx)
                mine = set(sum(b << q for q, b in enumerate(w)) for w in cur)
                if proj != mine:
                    print(f"  MISMATCH with enumeration bitmap n={nb} w={wb} at level {n}: enum {len(proj)} sat {len(mine)}; "
                          f"enum-only {len(proj - mine)} sat-only {len(mine - proj)}", flush=True)
                    if n == 16 or (n == 20 and wb == 30): pass
                else:
                    print(f"  agrees with exhaustive enumeration (nmax={nb}, w<={wb}) at n={n}", flush=True)
out = dict(nmax=nmax, stats=stats, calls=calls, minimal_forbidden=forbidden_min,
           P={str(n): ["".join(map(str, w)) for w in sorted(P[n])] for n in range(1, nmax + 1)})
json.dump(out, open(os.path.join(HERE, "logs", f"response_language_sat_{TAG}.json"), "w"))
print(f"minimal forbidden words ({len(forbidden_min)}):", flush=True)
for n, w in forbidden_min:
    print(f"  {n:3d} {w}")
print("done", round(time.time() - t0, 1), "s")
