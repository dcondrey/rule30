"""Positive control for two_scale_general.py's closure criterion: build the product automaton over ALL upper column
pairs (no failure condition), compute SCCs, and check that every actual run at period P with a length-Rp
predecessor starts at a node (U1,U2,L,0) sharing its SCC with (U2,U1,L~,target).  Usage: python positive_control.py R Rp P"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); P = int(sys.argv[3])
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
import two_scale_general as TS
# widen to all column pairs
TS.cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R)]
TS.cidx = {c: i for i, c in enumerate(TS.cols)}; TS.NC = len(TS.cols)
TS.N = TS.NC * TS.NC * TS.NL << TS.NPAR
G = TS.G
def upper_step_all(c, letter):
    mu, nu = TS.cols[c]; fp = G.freeze_par(mu, nu)
    if letter == '.': m2, n2 = G.advance(mu, 0, 0), G.advance(nu, 1, 0)
    else:
        beta = 1 if letter == 'T1' else 0
        m2, n2 = G.advance(nu, 1, beta), G.advance(mu, 0, beta)
    return TS.cidx[(m2, n2)], fp
TS.upper_step = upper_step_all
N = TS.N; enc = TS.enc; succs = TS.succs
print(f"all-pairs product: {N} nodes", flush=True)
index = {}; low = {}; onstack = set(); stack = []; comp = {}; ncomp = 0; counter = 0
for root in range(N):
    if root in index: continue
    work = [(root, iter(succs(root)))]
    index[root] = low[root] = counter; counter += 1; stack.append(root); onstack.add(root)
    while work:
        v, it = work[-1]; advanced = False
        for w in it:
            if w not in index:
                index[w] = low[w] = counter; counter += 1; stack.append(w); onstack.add(w)
                work.append((w, iter(succs(w)))); advanced = True; break
            elif w in onstack: low[v] = min(low[v], index[w])
        if advanced: continue
        work.pop()
        if work: u = work[-1][0]; low[u] = min(low[u], low[v])
        if low[v] == index[v]:
            while True:
                w = stack.pop(); onstack.discard(w); comp[w] = ncomp
                if w == v: break
            ncomp += 1
hits = set()
for u1 in range(TS.NC):
    for u2 in range(TS.NC):
        for L in range(TS.NL):
            if comp[enc(u1, u2, L, 0)] == comp[enc(u2, u1, L ^ 2, TS.target)]: hits.add((u1, u2, L))
print(f"twisted closed walks exist from {len(hits)} of {TS.NC * TS.NC * TS.NL} start states", flush=True)
# actual runs' start states
from collections import defaultdict
from cascade_pairs import expand, succ
h = P // 2; q = h // 2
start = (1, 1, 0, 1); seen = {start}; stk = [start]; adj = defaultdict(list)
while stk:
    st = stk.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > P: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stk.append(n)
runs = ok = 0
def starts(levels):
    djp = levels[2]; dj = levels[3 + Rp]
    rhop = [(djp >> tp) & 1 for tp in range(q)]
    def ltr(d, r): return [(d >> (tp + ((rhop[tp] ^ r) * q))) & 1 for tp in range(q)]
    la = [ltr(d, 0) for d in levels[2:3 + Rp]]; lb = [ltr(d, 1) for d in levels[2:3 + Rp]]
    def lcol(tr, tp): return sum(tr[1 + i][tp] << i for i in range(Rp))
    rho = [(dj >> t) & 1 for t in range(h)]
    def utr(d, r): return [(d >> (t + ((rho[t] ^ r) * h))) & 1 for t in range(h)]
    ua = [utr(d, 0) for d in levels[3 + Rp:]]; ub = [utr(d, 1) for d in levels[3 + Rp:]]
    def ucol(tr, t): return sum(tr[1 + i][t] << i for i in range(R))
    d2, d1 = levels[0], levels[1]
    low_ = ['T1' if (d1 >> tp) & 1 else ('T0' if (d2 >> tp) & 1 else '.') for tp in range(q)]
    out = []
    for tp in range(q):   # every rotation whose previous lower letter is not T0 (flag 0) -- and flag 1 starts too
        prev = low_[(tp - 1) % q]; fl = 1 if prev == 'T0' else 0
        u1 = TS.cidx[(ucol(ua, tp), ucol(ub, tp))]; u2 = TS.cidx[(ucol(ua, (tp + q) % h), ucol(ub, (tp + q) % h))]
        out.append((u1, u2, TS.encL(lcol(la, tp), lcol(lb, tp), rhop[tp], fl)))
    return out
def rec(path, want):
    global runs, ok
    if not want:
        runs += 1
        for s in starts([expand(path[0][2], path[0][3], P)] + [expand(s[0], s[1], P) for s in path]):
            if s in hits: ok += 1
            else: print("ACTUAL RUN START NOT A HIT", s); return
        return
    for v in adj[path[-1]]:
        if v[1] == want[0]: rec(path + [v], want[1:])
for s in seen:
    if s[1] <= q and s[3] <= q: rec([s], [h] + [h] * Rp + [P] * (R + 1))
print(f"R={R} Rp={Rp} P={P}: actual runs {runs}, start states (all rotations) {ok}, all hits: {ok == runs * q}")
