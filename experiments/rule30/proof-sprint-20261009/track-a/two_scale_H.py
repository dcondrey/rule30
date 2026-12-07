"""H-failure analysis for the two-scale product automaton (Python twin of two_scale_H.c).  Same states and steps as
two_scale_general.py over ALL upper column pairs; a step is allowed iff after it the four tracks (mu, nu on both laps)
have an EVEN number frozen at level j+R (H-failure at level j+R+1: all quarter-coset sums of 1_(Z_(j+R)) vanish).
mode 'mod m': BFS over (node, length mod 2^m) from every start of hitsH_R_Rp.txt; reports how many starts reach the
twisted goal at length = 0 mod 2^m (none => no H-failing walk of lower length divisible by 2^m).
mode 'wit qmax': exact-length witnesses for q = 2, 4, 8, ... <= qmax (and the shortest of any length).
Usage: python two_scale_H.py R Rp mod m | python two_scale_H.py R Rp wit qmax"""
import sys
R = int(sys.argv[1]); Rp = int(sys.argv[2]); mode = sys.argv[3]; arg = int(sys.argv[4])
sys.argv = [sys.argv[0], str(R), str(Rp)]
sys.path.insert(0, '.')
import two_scale_general as TS
G = TS.G
TS.cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R)]
TS.cidx = {c: i for i, c in enumerate(TS.cols)}; TS.NC = len(TS.cols); TS.N = TS.NC * TS.NC * TS.NL << TS.NPAR
enc, dec, target, NC, NL = TS.enc, TS.dec, TS.target, TS.NC, TS.NL
def upper_step(c, letter):
    mu, nu = TS.cols[c]; fp = G.freeze_par(mu, nu)
    if letter == '.': m2, n2 = G.advance(mu, 0, 0), G.advance(nu, 1, 0)
    else:
        beta = 1 if letter == 'T1' else 0
        m2, n2 = G.advance(nu, 1, beta), G.advance(mu, 0, beta)
    return TS.cidx[(m2, n2)], fp, G.frozen(m2, 0, R) ^ G.frozen(n2, 1, R)
def succs(node):
    u1, u2, acol, bcol, rho, fl, par = dec(node)
    out = []
    for ell in ('.', 'T0', 'T1'):
        if fl == 1 and ell != 'T1': continue
        if Rp == 0: la = 'T0' if ell == 'T1' else '.'; lb = 'T1'
        else: la = TS.lower_letter(acol, 0); lb = TS.lower_letter(bcol, 1)
        l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
        v1, fp1, fz1 = upper_step(u1, l1); v2, fp2, fz2 = upper_step(u2, l2)
        if fz1 ^ fz2: continue
        dpar = fp1 ^ fp2
        if l1 == 'T1': dpar ^= 1 << TS.B_UT1
        if l2 == 'T1': dpar ^= 1 << TS.B_UT1
        if ell != '.': dpar ^= 1 << TS.B_LT
        if ell == 'T1': dpar ^= 1 << TS.B_LT1
        for i in range(1, Rp + 1): dpar ^= (TS.frozen(acol, 0, i) ^ TS.frozen(bcol, 1, i)) << (TS.LF0 + i - 1)
        if ell == '.': a2, b2 = TS.advance(acol, Rp, 0, 0), TS.advance(bcol, Rp, 1, 0); rho2 = rho
        else:
            beta = 1 if ell == 'T1' else 0
            a2, b2 = TS.advance(bcol, Rp, 1, beta), TS.advance(acol, Rp, 0, beta); rho2 = rho ^ 1
        out.append((enc(v1, v2, TS.encL(a2, b2, rho2, 1 if ell == 'T0' else 0), par ^ dpar), ell, l1, l2))
    return out
cache = {}
def S(n):
    if n not in cache: cache[n] = succs(n)
    return cache[n]
starts = [tuple(map(int, line.split())) for line in open(f"hitsH_{R}_{Rp}.txt")]
if mode == 'mod':
    m = arg; MOD = 1 << m; reach = 0
    for (a, b, c, d, L) in starts:
        s0 = enc(TS.cidx[(a, b)], TS.cidx[(c, d)], L, 0); goal = enc(TS.cidx[(c, d)], TS.cidx[(a, b)], L ^ 2, target)
        seen = {(s0, 0)}; frontier = [(s0, 0)]
        while frontier:
            nxt = []
            for (n, k) in frontier:
                for (w, *_ ) in S(n):
                    st = (w, (k + 1) % MOD)
                    if st not in seen: seen.add(st); nxt.append(st)
            frontier = nxt
        if (goal, 0) in seen: reach += 1
    print(f"H R={R} Rp={Rp} mod 2^{m}: starts {len(starts)}, starts reaching the goal at length = 0 mod {MOD}: {reach}" + ("" if reach else f"  => no H-failing walk of lower length divisible by {MOD}"))
else:
    qmax = arg
    best = None
    for (a, b, c, d, L) in starts:
        s0 = enc(TS.cidx[(a, b)], TS.cidx[(c, d)], L, 0); goal = enc(TS.cidx[(c, d)], TS.cidx[(a, b)], L ^ 2, target)
        prev = {s0: None}; layer = [s0]; found = None
        for depth in range(1, qmax + 1):
            nxt = []
            for n in layer:
                for (w, ell, l1, l2) in S(n):
                    if w not in prev: prev[w] = (n, ell, l1, l2); nxt.append(w)
                    if w == goal and found is None and (depth & (depth - 1)) == 0: found = depth
            layer = nxt
            if found or not layer: break
        if found and (best is None or found < best[0]):
            path = [goal]
            while prev[path[-1]] is not None: path.append(prev[path[-1]][0])
            path.reverse(); best = (found, path, prev)
    if best is None: print(f"H R={R} Rp={Rp}: no power-of-two-length H-failing walk up to {qmax}")
    else:
        q, path, prev = best
        print(f"H R={R} Rp={Rp}: shortest power-of-two H-failing walk has lower length q={q} (P={4*q})")
        print("t'  ell  l1 l2 | lower (acol,bcol,rho,fl) | U1=(mu,nu) U2=(mu,nu) | frozen(level R) on 4 tracks")
        for t, (s, s2) in enumerate(zip(path, path[1:])):
            u1, u2, acol, bcol, rho, fl, par = dec(s); _, ell, l1, l2 = prev[s2]
            m1, n1 = TS.cols[u1]; m2, n2 = TS.cols[u2]
            fz = (G.frozen(m1, 0, R), G.frozen(n1, 1, R), G.frozen(m2, 0, R), G.frozen(n2, 1, R))
            print(f"{t:2d}  {ell:2s}   {l1:2s} {l2:2s} | ({acol},{bcol},{rho},{fl}) | ({m1:0{R}b},{n1:0{R}b}) ({m2:0{R}b},{n2:0{R}b}) | {fz}")
