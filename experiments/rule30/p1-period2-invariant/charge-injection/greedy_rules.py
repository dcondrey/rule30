"""Greedy injections: step j takes the newest (G1) or oldest (G2) unused 2 in its dependency set D_j. Also the tight word's D_j."""
import sys
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
import seam_history_inheritance as shi
from psi_kernel import Endpoint
def s(t): return "".join(map(str, t))
def words(n):
    out = []
    def rec(w):
        if len(w) == n: out.append(tuple(w)); return
        for x in (1, 2):
            if x == 1 and w and w[-1] == 1: continue
            rec(w + [x])
    rec([]); return out
def endpoint(seq):
    e = Endpoint()
    for x in seq: e.append(x)
    return e
def cut(Wp, Q, j, n):
    return endpoint(tuple(Wp) + tuple(Q[:j])).peek(Q[j])[1][n]
def deps(W, Q, r, n, c):
    return [[i for i in range(n) if cut(W[:i] + (3 - W[i],) + W[i + 1:], Q, j, n) != c] for j in range(r)]
def greedy(adj, newest):
    used, size = set(), 0
    for D in adj:
        cand = [i for i in D if i not in used]
        if cand:
            used.add(max(cand) if newest else min(cand)); size += 1
    return size
W = tuple(int(x) for x in "12212121212121212"); n = len(W)
e = endpoint(W); r, Q = shi.run(e, W, n, 2, "wide", n + 4)
print(f"tight word {s(W)} c=2 run={r} forced={s(Q)}")
for j, D in enumerate(deps(W, Q, r, n, 2)):
    print(f"  step {j}: D_j = {D}  (2-positions {[i for i in D if W[i] == 2]})")
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
for nn in range(8, NMAX + 1):
    worst = {(c, g): 99 for c in (2, 3) for g in ("newest", "oldest")}
    for X in words(nn):
        ex = endpoint(X)
        for c in (2, 3):
            rr, QQ = shi.run(ex, X, nn, c, "wide", nn + 4)
            if rr == 0: continue
            adj = [[i for i in D if X[i] == 2] for D in deps(X, QQ, rr, nn, c)]
            for g, nw in (("newest", True), ("oldest", False)):
                worst[(c, g)] = min(worst[(c, g)], greedy(adj, nw) - rr)
    print(f"n={nn}: min(greedy - run): " + ", ".join(f"c={c} {g} {v}" for (c, g), v in sorted(worst.items())))
