"""Boolean Koopman lift of Rule 30 and the Hankel path-determinant interface (independent check).

Monomials are frozensets of positions. K(m_A) = prod_{j in A} (X_(j-1) + X_j + X_(j+1) + X_j X_(j+1)) over GF(2)
with X^2 = X (rule 30); rules 90, 150, 210 as controls. Checks: c_n = [X_0] K^n X_0 against direct simulation;
Hankel determinants; and Lindstrom-Gessel-Viennot over GF(2) on the time-layered monomial graph: det of the
N x N leading Hankel matrix = parity of the number of vertex-disjoint path systems from ({0}, -j) to ({0}, i).
Writes lift_check.json."""
import json, sys
from itertools import permutations, product
from functools import lru_cache

LOCAL = {30: lambda j: [frozenset({j - 1}), frozenset({j}), frozenset({j + 1}), frozenset({j, j + 1})],
         90: lambda j: [frozenset({j - 1}), frozenset({j + 1})],
         150: lambda j: [frozenset({j - 1}), frozenset({j}), frozenset({j + 1})],
         210: lambda j: [frozenset({j - 1}), frozenset({j + 1}), frozenset({j, j + 1})]}

def make_K(rule):
    @lru_cache(maxsize=None)
    def K(A):
        poly = {frozenset(): 1}
        for j in sorted(A):
            new = {}
            for m in poly:
                for t in LOCAL[rule](j):
                    u = m | t; new[u] = new.get(u, 0) ^ 1
            poly = {m: 1 for m, v in new.items() if v}
        return frozenset(poly)
    return K

def centre(rule, T):
    x = {0: 1}; out = []
    f = {30: lambda a, b, c: a ^ (b | c), 90: lambda a, b, c: a ^ c, 150: lambda a, b, c: a ^ b ^ c, 210: lambda a, b, c: a ^ ((1 - b) & c)}[rule]
    for t in range(T):
        out.append(x.get(0, 0)); lo, hi = min(x, default=0) - 1, max(x, default=0) + 1
        x = {j: 1 for j in range(lo, hi + 1) if f(x.get(j - 1, 0), x.get(j, 0), x.get(j + 1, 0))}
    return out

def det2(M):
    M = [r[:] for r in M]; n = len(M)
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c]), None)
        if p is None: return 0
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            if M[r][c]: M[r] = [a ^ b for a, b in zip(M[r], M[c])]
    return 1

ROOT = frozenset({0}); out = {}
for rule in (30, 90, 150, 210):
    K = make_K(rule); c = centre(rule, 9)
    poly = {ROOT}; coef = []; sizes = []
    for n in range(7):
        coef.append(int(ROOT in poly)); sizes.append(len(poly))
        nxt = {}
        for m in poly:
            for u in K(m): nxt[u] = nxt.get(u, 0) ^ 1
        poly = {m for m, v in nxt.items() if v}
    dets = [det2([[c[i + j] for j in range(N)] for i in range(N)]) for N in range(1, 5)]
    # LGV on the layered graph for N = 2, 3
    def paths(length):
        ps = [[ROOT]]
        for _ in range(length): ps = [p + [u] for p in ps for u in K(p[-1])]
        return [p for p in ps if p[-1] == ROOT]
    lgv = {}
    for N in (2, 3):
        total = 0
        for perm in permutations(range(N)):
            # source j at time -j goes to sink perm[j] at time perm[j]; path length j + perm[j]
            fams = [[frozenset(zip(p, range(-j, perm[j] + 1))) for p in paths(j + perm[j])] for j in range(N)]
            cnt = 0
            for combo in product(*fams):
                seen = set(); ok = True
                for vs in combo:
                    if seen & vs: ok = False; break
                    seen |= vs
                cnt += ok
            total += cnt
        lgv[N] = dict(disjoint_systems=total, parity=total & 1, det=dets[N - 1])
    out[rule] = dict(centre=c[:7], coef_X0=coef, agree=c[:7] == coef, monomials=sizes, hankel_dets_1_to_4=dets, lgv=lgv)
    print(rule, out[rule], flush=True)
json.dump(out, open("lift_check.json", "w"), indent=1)
