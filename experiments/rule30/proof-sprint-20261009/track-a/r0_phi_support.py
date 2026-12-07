"""Where C' lives: in the abstract R0 system, for every solution and level k = j+R, the support of Phi_k (positions with
exactly one frozen track).  Tabulates the weight distribution of Phi_k, and for weight-2 cases the gap letters / lower
letters at the two positions, and whether supp(Phi_k) meets each lap / each lower-letter class / T-points.
Usage: python r0_phi_support.py q RMAX"""
import sys
q = int(sys.argv[1]); RMAX = int(sys.argv[2])
sys.argv = [sys.argv[0], str(q), '0']
import r0_pair_language as PL
h = 2 * q
from collections import Counter
wt = Counter(); w2 = Counter(); laps = Counter(); classes = Counter(); tot = Counter()
for G in PL.words:
    gap, y, z = PL.gapword(G)
    sols = [([0] * h, [0] * h)]
    for R in range(1, RMAX + 1):
        new = []
        for (mus, nus) in sols: new.extend(PL.run_level(gap, mus, nus, R))
        sols = new
        for (mu, nu) in sols:
            tot[R] += 1
            phi = [PL.frozen(mu[t], 0, R) ^ PL.frozen(nu[t], 1, R) for t in range(h)]
            sup = [t for t in range(h) if phi[t]]
            wt[(R, len(sup))] += 1
            lap1 = any(t < q for t in sup); lap2 = any(t >= q for t in sup)
            laps[(R, lap1, lap2)] += 1
            # lower letters at the support positions
            low = ''.join(sorted(G[t % q] for t in sup)); gl = ''.join(sorted(gap[t] for t in sup))
            onT = all(gap[t] != '.' for t in sup); offT = all(gap[t] == '.' for t in sup)
            classes[(R, 'all on T' if onT else ('all off T' if offT else 'mixed'))] += 1
            if len(sup) == 2:
                w2[(R, gl, low, (sup[1] - sup[0]) % h)] += 1
for R in range(1, RMAX + 1):
    print(f"R={R}: {tot[R]} solutions; |supp Phi| distribution {dict(sorted((k[1], v) for k, v in wt.items() if k[0] == R))}")
    print(f"   support meets (lap1, lap2): {dict(((k[1], k[2]), v) for k, v in laps.items() if k[0] == R)}")
    print(f"   support vs T: {dict((k[1], v) for k, v in classes.items() if k[0] == R)}")
    ww = sorted(((k[1], k[2], k[3]), v) for k, v in w2.items() if k[0] == R)
    if ww: print(f"   weight-2 cases (gap letters, lower letters, distance): {ww[:12]}")
