"""In the abstract R0 system (r0_pair_language.py enumeration), test per level k = j+R:
  H  : S_k = e_k + tau' e_k nonconstant on Z/q   (ord(d_k) <= q-2)
  H' : S_k not identically 0                       (ord(d_k) <= q-1)
  C' : Phi_(k) not identically 0 (e_(k+1) nonconstant), reported at level k
Counts solutions violating each.  Usage: python r0_H_variants.py q RMAX [both]"""
import sys
q = int(sys.argv[1]); RMAX = int(sys.argv[2]); BOTH = len(sys.argv) > 3
sys.argv = [sys.argv[0], str(q), '0'] + (['both'] if BOTH else [])
import r0_pair_language as PL
h = 2 * q
from collections import Counter
viol = Counter(); tot = Counter(); examples = {}
for G in PL.words:
    gap, y, z = PL.gapword(G)
    sols = [([0] * h, [0] * h)]
    for R in range(1, RMAX + 1):
        new = []
        for (mus, nus) in sols: new.extend(PL.run_level(gap, mus, nus, R))
        sols = new
        for (mu, nu) in sols:
            tot[R] += 1
            e = [((mu[t] ^ nu[t]) >> (R - 1)) & 1 for t in range(h)]
            S = [e[t] ^ e[t + q] for t in range(q)]
            if all(s == 0 for s in S): viol[('Hp0', R)] += 1; examples.setdefault(('Hp0', R), (G, gap, mu, nu))
            if all(s == 1 for s in S): viol[('H1', R)] += 1; examples.setdefault(('H1', R), (G, gap, mu, nu))
            if all(PL.frozen(mu[t], 0, R) == PL.frozen(nu[t], 1, R) for t in range(h)): viol[("Cp", R)] += 1
print(f"q={q}" + (" both T'1 parities" if BOTH else ""))
for R in range(1, RMAX + 1):
    print(f"  R={R}: solutions {tot[R]}, S==0 (H' fail) {viol[('Hp0', R)]}, S==1 (H fail only) {viol[('H1', R)]}, C' fail {viol[('Cp', R)]}")
for key, (G, gap, mu, nu) in sorted(examples.items()):
    R = key[1]
    print(f"  example {key}: G={G} gap={gap}")
    for r in range(1, R + 1):
        e = ''.join(str(((mu[t] ^ nu[t]) >> (r - 1)) & 1) for t in range(h)); m = ''.join(str((mu[t] >> (r - 1)) & 1) for t in range(h))
        print(f"     k=j+{r}: e={e} mu={m}")
