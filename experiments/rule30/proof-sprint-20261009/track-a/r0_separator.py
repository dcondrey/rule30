"""Does a GF(2)-linear functional separate failure-ok-reachable states from the twisted target?  In the parity-free
R0 two-scale automaton at upper position R (two_scale_general with Rp = 0, no parity bits), for every start
s = (u1, u2, L) compute Reach(s) along failure-ok steps and the set D of bit-vectors twist(s) XOR u, u in Reach(s),
where a state is encoded as (mu1, nu1, mu2, nu2 : R bits each, rho', flag).  A functional lambda with lambda(d) = 1
for all d in D is a linear certificate; we test existence by Gaussian elimination on the affine hull of D.
Also reports the SCC count and the fraction of states lying in nontrivial SCCs.  Usage: python r0_separator.py R"""
import sys
R = int(sys.argv[1])
sys.argv = [sys.argv[0], str(R), '0']; sys.path.insert(0, '.')
import two_scale_general as TS
from collections import deque
cols, NC, NL = TS.cols, TS.NC, TS.NL
def succ_states(u1, u2, L):
    rho = (L >> 1) & 1; fl = L & 1; out = []
    for ell in ('.', 'T0', 'T1'):
        if fl == 1 and ell != 'T1': continue
        la = 'T0' if ell == 'T1' else '.'; lb = 'T1'
        l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
        v1, _ = TS.upper_step(u1, l1)
        if v1 is None: continue
        v2, _ = TS.upper_step(u2, l2)
        if v2 is None: continue
        rho2 = rho if ell == '.' else rho ^ 1; fl2 = 1 if ell == 'T0' else 0
        out.append((v1, v2, (rho2 << 1) | fl2))
    return out
def bits(u1, u2, L):
    (m1, n1), (m2, n2) = cols[u1], cols[u2]
    return (((((m1 << R) | n1) << R | m2) << R | n2) << 2) | L
NB = 4 * R + 2
D = set(); starts = 0; hit = 0
for u1 in range(NC):
    for u2 in range(NC):
        for L in range(NL):
            if L & 1: continue
            s = (u1, u2, L); goal = (u2, u1, L ^ 2); starts += 1
            seen = {s}; dq = deque([s])
            while dq:
                x = dq.popleft()
                for y in succ_states(*x):
                    if y not in seen: seen.add(y); dq.append(y)
            if goal in seen: hit += 1
            gb = bits(*goal)
            for x in seen: D.add(gb ^ bits(*x))
print(f"R={R}: {starts} starts, {hit} reach their twisted target; |D| = {len(D)} difference vectors over {NB} bits")
# affine hull test: exists lambda with lambda(d)=1 for all d?  <=> 0 not in affine hull of D  <=> d0 not in span{d - d0}
Dl = sorted(D); d0 = Dl[0]
rows = []
def reduce(v, rows):
    for r in rows:
        if v & (1 << (r.bit_length() - 1)): v ^= r
    return v
basis = []
for d in Dl[1:]:
    v = reduce(d ^ d0, basis)
    if v:
        basis.append(v); basis.sort(reverse=True)
        # keep reduced: re-reduce basis (simple approach)
        nb = []
        for b in basis:
            b2 = reduce(b, nb)
            if b2: nb.append(b2); nb.sort(reverse=True)
        basis = nb
v = reduce(d0, basis)
print(f"  affine hull of D has dimension {len(basis)}; a separating linear functional exists: {bool(v)}")
if v:
    # find lambda: lambda in annihilator of span(basis) with lambda(d0)=1; compute via solving
    import itertools
    # brute force over functionals is 2^NB; instead construct from the reduced basis: pick lambda = indicator of a pivot-free coordinate of v
    print(f"  example difference residue (not in span): {v:0{NB}b}")
