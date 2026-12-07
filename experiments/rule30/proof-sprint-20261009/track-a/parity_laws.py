"""Affine parity laws of the upper run's tracks on actual runs.  For every run at period P = 2h of length >= K
(levels j+1..j+K at period P) and every position t in Z/h, the local pattern is (mu_(j+1..j+K)(t), nu_(j+1..j+K)(t),
letter(t)); the parity vector v in GF(2)^(4^K * 3) counts each pattern mod 2 over the lap.  A law is c with c.v
constant over all runs; the laws form the annihilator of span{v - v0}.  Prints the law space modulo the known laws
(|T| odd, |T1| even, freeze parities at levels j+1..j+K-1 even) and writes laws_P_K.json.
Usage: python parity_laws.py P K"""
import sys, json
from collections import defaultdict
from cascade_pairs import expand, succ
PS = [int(x) for x in sys.argv[1].split(',')]; K = int(sys.argv[2]); PMAX = max(PS)
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > PMAX: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
NPAT = (1 << (2 * K)) * 3
def pat(mu, nu, letter): return (mu << K | nu) * 3 + letter
vecs = set(); nruns = 0
def run_vec(levels):
    """levels: d_(j-2), d_(j-1), d_j, d_(j+1..j+K) as P-bit ints"""
    P = len(bin(levels[2])) and PCUR; h = P // 2
    dj = levels[2]; z = levels[0]; y = levels[1]
    rho = [(dj >> t) & 1 for t in range(h)]
    v = 0
    for t in range(h):
        tm = t + rho[t] * h; tn = t + (1 - rho[t]) * h
        mu = sum(((levels[3 + i] >> tm) & 1) << i for i in range(K))
        nu = sum(((levels[3 + i] >> tn) & 1) << i for i in range(K))
        letter = 2 if (y >> t) & 1 else (1 if (z >> t) & 1 else 0)
        v ^= 1 << pat(mu, nu, letter)
    return v
PCUR = None
def rec(path, want):
    global nruns, PCUR
    if not want:
        nruns += 1; PCUR = path[-1][1]
        vecs.add(run_vec([expand(path[0][2], path[0][3], PCUR)] + [expand(s[0], s[1], PCUR) for s in path])); return
    for v in adj[path[-1]]:
        if v[1] == want[0]: rec(path + [v], want[1:])
for P in PS:
    h = P // 2
    for s in seen:
        if s[1] != h: continue      # s = (d_(j-1), h, d_(j-2), p)
        rec([s], [P] * (K + 1))
    print(f"P={P}: cumulative runs {nruns}, distinct parity vectors {len(vecs)}")
vecs = list(vecs); v0 = vecs[0]
print(f"P in {PS} K={K}: runs {nruns}, distinct parity vectors {len(vecs)}, pattern space dim {NPAT}")
# row-reduce span of differences over GF(2) (ints as bit vectors)
basis = []   # list of (pivot, vec)
for v in vecs[1:]:
    d = v ^ v0
    for (p, b) in basis:
        if (d >> p) & 1: d ^= b
    if d:
        p = d.bit_length() - 1
        # keep basis reduced
        for i, (pp, bb) in enumerate(basis):
            if (bb >> p) & 1: basis[i] = (pp, bb ^ d)
        basis.append((p, d))
rank = len(basis); print(f"rank of difference span {rank}; law space dim {NPAT - rank}")
# annihilator basis: free coordinates = non-pivots; for each free coordinate f, law c = e_f + sum over pivots p with (b_p has bit f) ... standard
pivots = {p: b for (p, b) in basis}
laws = []
for f in range(NPAT):
    if f in pivots: continue
    c = 1 << f
    for p, b in pivots.items():
        if (b >> f) & 1: c |= 1 << p
    laws.append(c)
# verify
for c in laws:
    vals = {bin(c & v).count('1') & 1 for v in vecs}
    assert len(vals) == 1
# express known laws and quotient
def law_vec(pred): return sum(1 << pat(mu, nu, l) for mu in range(1 << K) for nu in range(1 << K) for l in range(3) if pred(mu, nu, l))
known = [law_vec(lambda mu, nu, l: l != 0), law_vec(lambda mu, nu, l: l == 2)]
def frozen(col, base, lvl):
    a = (col >> (lvl - 1)) & 1; b = base if lvl == 1 else (col >> (lvl - 2)) & 1
    return a == 0 and b == 0
for lvl in range(1, K):
    known.append(law_vec(lambda mu, nu, l, lvl=lvl: frozen(mu, 0, lvl) != frozen(nu, 1, lvl)))
# reduce laws modulo span(known) -- count how many independent new laws
kb = []
for k in known:
    d = k
    for (p, b) in kb:
        if (d >> p) & 1: d ^= b
    if d: kb.append((d.bit_length() - 1, d))
new = []
for c in laws:
    d = c
    for (p, b) in kb:
        if (d >> p) & 1: d ^= b
    for (p, b) in new:
        if (d >> p) & 1: d ^= b
    if d: new.append((d.bit_length() - 1, d))
print(f"known laws span {len(kb)}; independent NEW laws: {len(new)}")
def show(c):
    terms = [(mu, nu, l) for mu in range(1 << K) for nu in range(1 << K) for l in range(3) if (c >> pat(mu, nu, l)) & 1]
    val = bin(c & v0).count('1') & 1
    return f"sum over {len(terms)} patterns = {val}: " + ' '.join(f"({mu:0{K}b},{nu:0{K}b},{['.','T0','T1'][l]})" for mu, nu, l in terms[:14]) + (' ...' if len(terms) > 12 else '')
for (p, c) in new[:10]: print("  ", show(c))
json.dump({"P": PS, "K": K, "new_laws": [[c, bin(c & v0).count('1') & 1] for (p, c) in new]}, open(f"laws_{'_'.join(map(str,PS))}_{K}.json", "w"))
for (p, c) in new[10:]: print("  ", show(c))
