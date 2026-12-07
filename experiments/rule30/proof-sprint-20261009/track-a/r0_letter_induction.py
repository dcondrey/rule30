"""Letter-language induction test for the abstract R0 system.
Extended two-lap letter of level k at t' in Z/q: (lower letter, rho', lap-1 tuple, lap-2 tuple) with lap tuple
  (mu_k, nu_k, fmu_k, fnu_k, fmu_(k-1), fnu_(k-1))  [f = frozen indicators at levels k and k-1 on that track].
Level j (R = 0) is included: (mu_j, nu_j) = (0, 1), fmu_j = [y = 0], fnu_j = 0, f_(j-1) = (0, 0) (nothing frozen at j-1
with the convention that level j-2 = z: f_(j-1) = [y=0][z=0]; we record it exactly).
(1) collect L = set of letters over all solutions, q in QS, R <= RMAX;
(2) closure: for every letter in L and every start choice (e_(k+1), mu_(k+1)) per lap, the generated level-(k+1)
    letter must lie in L;
(3) failure search: closed twisted walks over L-letters whose (mu_k, nu_k) transitions follow the exact level-k step,
    with level k+1 integrated and failing (f^mu_(k+1) = f^nu_(k+1)) at every position.
Usage: python r0_letter_induction.py RMAX q1 [q2 ...]"""
import sys
RMAX = int(sys.argv[1]); QS = [int(x) for x in sys.argv[2:]]
from collections import deque
L = set()
def collect(q):
    sys.argv = [sys.argv[0], str(q), '0']
    import importlib, r0_pair_language as PL
    importlib.reload(PL)
    h = 2 * q
    def fro(col, base, lvl):
        if lvl == 0: return 0
        return PL.frozen(col, base, lvl)
    for G in PL.words:
        gap, y, z = PL.gapword(G)
        rho = [1 if gap[t] == '1' else 0 for t in range(q)]
        sols = [([0] * h, [0] * h)]
        for R in range(0, RMAX + 1):
            if R >= 1:
                new = []
                for (mus, nus) in sols: new.extend(PL.run_level(gap, mus, nus, R))
                sols = new
            for (mu, nu) in sols:
                for t in range(q):
                    tup = []
                    for Lp in (0, 1):
                        tt = t + Lp * q
                        if R == 0:
                            m, n = 0, 1; fm = int(y[tt] == 0); fn = 0; fm1 = int(y[tt] == 0 and z[tt] == 0); fn1 = fm1
                        else:
                            m, n = (mu[tt] >> (R - 1)) & 1, (nu[tt] >> (R - 1)) & 1
                            fm, fn = PL.frozen(mu[tt], 0, R), PL.frozen(nu[tt], 1, R)
                            if R == 1: fm1 = int(y[tt] == 0); fn1 = 0
                            else: fm1, fn1 = PL.frozen(mu[tt], 0, R - 1), PL.frozen(nu[tt], 1, R - 1)
                        tup.append((m, n, fm, fn, fm1, fn1))
                    L.add((G[t], rho[t], tup[0], tup[1]))
for q in QS: collect(q)
print(f"letters collected: {len(L)} (q in {QS}, R <= {RMAX})")
def isT(lw, rho, Lp): return True if (rho == 1) == (Lp == 0) else (lw == '1')
def step_lap(tup, T, e1, m1):
    """level-k tuple at t, level-(k+1) values (e1 = e_(k+1), m1 = mu_(k+1)) at t -> new (mu_k,nu_k) at t+1 and (e1,m1) at t+1,
    and the level-(k+1) tuple at t (mu_(k+1), nu_(k+1), fmu_(k+1), fnu_(k+1), fmu_k, fnu_k)."""
    m, n, fm, fn, fm1, fn1 = tup
    nxt_tuple = (m1, m1 ^ e1, int(m1 == 0 and m == 0), int((m1 ^ e1) == 0 and n == 0), fm, fn)
    ek = m ^ n; ek2 = ek ^ fm1 ^ fn1
    m2 = m ^ 1 ^ fm1 ^ (ek2 if T else 0); n2 = m2 ^ ek2
    e12 = e1 ^ fm ^ fn; m12 = m1 ^ 1 ^ fm ^ (e12 if T else 0)
    return (m2, n2), (e12, m12), nxt_tuple
# (2) closure under free start bits
bad = set()
for (lw, rho, t1, t2) in L:
    for bits in range(16):
        e = [(bits >> 0) & 1, (bits >> 2) & 1]; m = [(bits >> 1) & 1, (bits >> 3) & 1]
        nt = []
        for Lp, tup in ((0, t1), (1, t2)):
            _, _, nxt = step_lap(tup, isT(lw, rho, Lp), e[Lp], m[Lp]); nt.append(nxt)
        if (lw, rho, nt[0], nt[1]) not in L: bad.add((lw, rho, nt[0], nt[1]))
print(f"(2) closure: generated letters not in L: {len(bad)}")
for b in sorted(bad)[:12]: print("    ", b)
# (3) failure walk search over L with exact (mu_k, nu_k) transitions
byprefix = {}
for (lw, rho, t1, t2) in L: byprefix.setdefault((lw, rho), []).append((t1, t2))
def fails(tup, e1, m1):
    m, n = tup[0], tup[1]; return int(m1 == 0 and m == 0) == int((m1 ^ e1) == 0 and n == 0)
# state: (rho, flag, t1, t2, e_a, m_a, e_b, m_b) at position t' BEFORE reading the lower letter; twisted closure after q
# steps: (rho^1, 0, t2', t1', e_b, m_b, e_a, m_a) == start, any q (any length)  -> search cycles in the graph whose
# nodes are states and whose edges read a lower letter; the twist is handled by searching a walk from s to twist(s).
def succs(st):
    rho, fl, t1, t2, ea, ma, eb, mb = st
    out = []
    for lw in ('.', '0', '1'):
        if fl == 1 and lw != '1': continue
        if (lw, rho, t1, t2) not in L: continue
        if not (fails(t1, ea, ma) and fails(t2, eb, mb)): continue
        Ta, Tb = isT(lw, rho, 0), isT(lw, rho, 1)
        (ma2k, na2k), (ea2, ma2), _ = step_lap(t1, Ta, ea, ma)
        (mb2k, nb2k), (eb2, mb2), _ = step_lap(t2, Tb, eb, mb)
        rho2 = rho ^ (lw != '.'); fl2 = int(lw == '0')
        for (u1, u2) in byprefix_any.get((rho2, ma2k, na2k, mb2k, nb2k), []):
            out.append((rho2, fl2, u1, u2, ea2, ma2, eb2, mb2))
    return out
byprefix_any = {}
for (lw, rho, t1, t2) in L: byprefix_any.setdefault((rho, t1[0], t1[1], t2[0], t2[1]), set()).add((t1, t2))
# enumerate start states = all (rho, 0, t1, t2, e, m, e, m) with (t1,t2) in some letter; BFS to the twisted partner
starts = set()
for (lw, rho, t1, t2) in L:
    for bits in range(16):
        starts.add((rho, 0, t1, t2, (bits >> 0) & 1, (bits >> 1) & 1, (bits >> 2) & 1, (bits >> 3) & 1))
print(f"(3) failure search: {len(starts)} start states")
found = 0; witness = None
for s in starts:
    rho, fl, t1, t2, ea, ma, eb, mb = s
    goal = (rho ^ 1, 0, t2, t1, eb, mb, ea, ma)
    seen = {s}; dq = deque([s])
    while dq:
        u = dq.popleft()
        for v in succs(u):
            if v == goal: found += 1; witness = witness or s; dq.clear(); break
            if v not in seen: seen.add(v); dq.append(v)
print(f"(3) start states admitting a twisted closed failing walk: {found}" + (f"; e.g. {witness}" if witness else " -> C' at every level follows from letter membership"))
