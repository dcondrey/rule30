"""Strict soundness of two_scale_general.py: every reachable run at period P = 2h whose preceding run (at h) has
length exactly Rp is a walk of the product automaton, validated at EVERY lower position t' (not only where the upper
failure condition holds): lower letter allowed by the flag, lower track columns and rho' equal the actual tracks and
step as the automaton steps them, the derived upper letters equal the actual letters at t' and t'+h/2, the upper
columns on both laps step by the raw advance, the accumulated parity equals target, and the twisted closure holds.
Usage: python two_scale_soundness.py R Rp P"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); P = int(sys.argv[3])
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
from collections import defaultdict
import two_scale_general as TS
import gap_automaton as G
from cascade_pairs import expand, succ
h = P // 2; q = h // 2
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > P: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
runs = checked = bad = failing = 0
def raw_upper(c, letter):
    mu, nu = c
    if letter == '.': return G.advance(mu, 0, 0), G.advance(nu, 1, 0)
    b = 1 if letter == 'T1' else 0
    return G.advance(nu, 1, b), G.advance(mu, 0, b)
def walk(levels):
    """levels: d_(j'-2), d_(j'-1), d_j', d_(j'+1) .. d_(j-1) [Rp of them], d_j, d_(j+1) .. d_(j+R); all as P-bit ints"""
    global checked, bad, failing
    M = (1 << P) - 1
    djp = levels[2]; dj = levels[3 + Rp]
    # lower tracks on Z/q relative to d_j' (period h): rho'(t') = d_j'(t'); a' = where d_j' = 0
    rhop = [(djp >> tp) & 1 for tp in range(q)]
    def ltr(d, r): return [(d >> (tp + ((rhop[tp] ^ r) * q))) & 1 for tp in range(q)]
    la = [ltr(d, 0) for d in levels[2:3 + Rp]]; lb = [ltr(d, 1) for d in levels[2:3 + Rp]]   # index 0 = level j'
    def lcol(tr, tp): return sum(tr[1 + i][tp] << i for i in range(Rp))
    # upper tracks on Z/h relative to d_j
    rho = [(dj >> t) & 1 for t in range(h)]
    def utr(d, r): return [(d >> (t + ((rho[t] ^ r) * h))) & 1 for t in range(h)]
    ua = [utr(d, 0) for d in levels[3 + Rp:]]; ub = [utr(d, 1) for d in levels[3 + Rp:]]      # index 0 = level j
    def ucol(tr, t): return sum(tr[1 + i][t] << i for i in range(R))
    dj1 = levels[2 + Rp]; dj2 = levels[1 + Rp]
    def upper_letter(t):
        y = (dj1 >> t) & 1; z = (dj2 >> t) & 1
        return 'T1' if y else ('T0' if z else '.')
    low = []
    d2, d1 = levels[0], levels[1]       # d_(j'-2), d_(j'-1): lowest gap word
    for tp in range(q):
        a = (d1 >> tp) & 1; b = (d2 >> tp) & 1
        low.append('T1' if a else ('T0' if b else '.'))
    t1 = next(tp for tp in range(q) if low[tp] == 'T1')
    order = [(t1 + 1 + k) % q for k in range(q)]
    fl = 0; par = 0
    U1_0 = (ucol(ua, order[0]), ucol(ub, order[0])); U2_0 = (ucol(ua, (order[0] + q) % h), ucol(ub, (order[0] + q) % h))
    allfail = True
    for tp in order:
        ell = low[tp]
        if fl == 1 and ell != 'T1': bad += 1; print("lower flag violated"); return
        acol, bcol = lcol(la, tp), lcol(lb, tp)
        # letters the automaton derives
        if Rp == 0: lea = 'T0' if ell == 'T1' else '.'; leb = 'T1'
        else: lea = TS.lower_letter(acol, 0); leb = TS.lower_letter(bcol, 1)
        r = rhop[tp]
        l1 = lea if r == 0 else leb; l2 = lea if r == 1 else leb
        if l1 != upper_letter(tp) or l2 != upper_letter((tp + q) % h): bad += 1; print("upper letter mismatch", tp, l1, upper_letter(tp), l2, upper_letter((tp+q) % h)); return
        c1 = (ucol(ua, tp), ucol(ub, tp)); c2 = (ucol(ua, (tp + q) % h), ucol(ub, (tp + q) % h))
        if not (G.failure_ok(*c1) and G.failure_ok(*c2)): allfail = False
        n1 = (tp + 1) % q
        # successors in absolute Z/h: lap 1 at t = tp, lap 2 at t = tp + q; the wrap tp = q-1 crosses laps
        s1 = (tp + 1) % h; s2 = (tp + q + 1) % h
        if raw_upper(c1, l1) != (ucol(ua, s1), ucol(ub, s1)): bad += 1; print("upper step mismatch lap 1", tp); return
        if raw_upper(c2, l2) != (ucol(ua, s2), ucol(ub, s2)): bad += 1; print("upper step mismatch lap 2", tp); return
        # lower step
        if ell == '.': a2, b2 = TS.advance(acol, Rp, 0, 0), TS.advance(bcol, Rp, 1, 0); r2 = r
        else:
            beta = 1 if ell == 'T1' else 0
            a2, b2 = TS.advance(bcol, Rp, 1, beta), TS.advance(acol, Rp, 0, beta); r2 = r ^ 1
        if tp == q - 1: r2 ^= 1        # d_j' has complementary halves: rho'(0) = rho'(q-1) + 1_T'(q-1) + 1
        if (a2, b2) != (lcol(la, n1), lcol(lb, n1)) or r2 != rhop[n1]: bad += 1; print("lower step mismatch", tp); return
        # parity
        dpar = G.freeze_par(*c1) ^ G.freeze_par(*c2)
        if l1 == 'T1': dpar ^= 1 << TS.B_UT1
        if l2 == 'T1': dpar ^= 1 << TS.B_UT1
        if ell != '.': dpar ^= 1 << TS.B_LT
        if ell == 'T1': dpar ^= 1 << TS.B_LT1
        for i in range(1, Rp + 1): dpar ^= (TS.frozen(acol, 0, i) ^ TS.frozen(bcol, 1, i)) << (TS.LF0 + i - 1)
        par ^= dpar; fl = 1 if ell == 'T0' else 0
    checked += 1
    if par != TS.target or fl != 0: bad += 1; print("parity/flag mismatch", bin(par), bin(TS.target), fl); return
    # twisted closure (lap 1 ends at lap 2's start and vice versa) is immediate from indexing in absolute Z/h; the
    # automaton's closure target flips rho' once: check that the toggle count agrees
    if (sum(1 for tp in range(q) if low[tp] != '.') + 1) % 2 != 0: bad += 1; print("rho' closure"); return
    if allfail: failing += 1
def rec(path, want):
    global runs
    if not want:
        runs += 1; walk([expand(path[0][2], path[0][3], P)] + [expand(s[0], s[1], P) for s in path]); return
    for v in adj[path[-1]]:
        if v[1] == want[0]: rec(path + [v], want[1:])
# path periods: d_(j'-1): <= q (any), d_j': h, Rp levels at h, d_j: P, R levels at P
for s in seen:
    if s[1] <= q and s[3] <= q: rec([s], [h] + [h] * Rp + [P] * (R + 1))
print(f"R={R} Rp={Rp} P={P}: runs {runs}, validated {checked}, all-positions-failing {failing}, mismatches {bad}")
