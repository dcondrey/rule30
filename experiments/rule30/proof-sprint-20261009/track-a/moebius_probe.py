"""Moebius (1+x)-adic coefficients of the freeze set along reachable runs.
For a P-periodic word d, d = sum_i c_i (1+x)^i with c_i = sum_{t superset i} d(t) mod 2 (bitwise containment on Z/P).
ord(d) = min{i : c_i = 1}.  C' at level k <=> ord(1_{Z_k}) < h (Z_k = {d_k = d_(k-1) = 0}).  Doubling at k+1 <=> c_0 = 1.
Prints, per period P and run position, the distribution of ord(1_Z) and of the low coefficient pattern.
Usage: python moebius_probe.py E"""
import sys
sys.path.insert(0, '.')
from collections import Counter, defaultdict
from cascade_pairs import expand, succ
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
def moebius(word, P):
    """c_i = sum_{t ⊇ i} word(t) mod 2, via subset-sum (zeta over supersets) in char 2."""
    c = [(word >> t) & 1 for t in range(P)]
    b = 1
    while b < P:
        for t in range(P):
            if not (t & b): c[t] ^= c[t | b]
        b <<= 1
    return c
# run position: for pairs with pa == pb == P, position = depth from the entry pair (pb = P/2); compute by BFS over the in-run graph
pos = {}
for s in seen:
    if s[3] == s[1] // 2 and s[1] >= 4: pos[s] = 0
frontier = [s for s in pos]
while frontier:
    nxt = []
    for s in frontier:
        for v in adj[s]:
            if v[1] == s[1] and v[3] == s[1] and v not in pos:
                pos[v] = pos[s] + 1; nxt.append(v)
    frontier = nxt
stats = defaultdict(Counter); lowpat = defaultdict(Counter)
for s, r in pos.items():
    A_, pa, B_, pb = s; P = pa; h = P // 2
    Z = ~(expand(A_, pa, P) | expand(B_, pb, P)) & ((1 << P) - 1)
    c = moebius(Z, P)
    o = next((i for i in range(P) if c[i]), P)
    stats[(P, r)][o] += 1
    lowpat[(P, r)][''.join(str(x) for x in c[:min(8, h)])] += 1
for key in sorted(stats):
    P, r = key
    print(f"P={P} pos={r}: n={sum(stats[key].values())} ord(1_Z) dist {sorted(stats[key].items())}")
    pats = lowpat[key]
    print(f"      low coeff c_0..c_{min(8,P//2)-1} patterns ({len(pats)}): {sorted(pats.items(), key=lambda kv: -kv[1])[:8]}")
