"""Print the deep abstract-R0 solutions (q, RMAX): for each lower word with a solution at position RMAX, show the gap
word and, per level, e_k, mu_k, the frozen indicators and Phi_k.  Usage: python r0_eternal.py q RMAX [maxshow]"""
import sys
sys.argv, args = [sys.argv[0], sys.argv[1], sys.argv[2]], sys.argv[1:]
q = int(args[0]); RMAX = int(args[1]); maxshow = int(args[2]) if len(args) > 2 else 3
import r0_pair_language as PL   # runs its main enumeration for (q, RMAX); reuse helpers
h = 2 * q
shown = 0
for G in PL.words:
    gap, y, z = PL.gapword(G)
    sols = [([0] * h, [0] * h)]
    for R in range(1, RMAX + 1):
        new = []
        for (mus, nus) in sols: new.extend(PL.run_level(gap, mus, nus, R))
        sols = new
    if not sols: continue
    shown += 1
    if shown > maxshow: break
    print(f"\nG={G}  gap={gap}  solutions at R={RMAX}: {len(sols)}")
    mu, nu = sols[0]
    for R in range(1, RMAX + 1):
        e = ''.join(str(((mu[t] ^ nu[t]) >> (R - 1)) & 1) for t in range(h))
        m = ''.join(str((mu[t] >> (R - 1)) & 1) for t in range(h))
        fm = ''.join(str(PL.frozen(mu[t], 0, R)) for t in range(h)); fn = ''.join(str(PL.frozen(nu[t], 1, R)) for t in range(h))
        phi = ''.join(str(PL.frozen(mu[t], 0, R) ^ PL.frozen(nu[t], 1, R)) for t in range(h))
        print(f"  k=j+{R}: e={e} mu={m} fmu={fm} fnu={fn} Phi={phi}")
