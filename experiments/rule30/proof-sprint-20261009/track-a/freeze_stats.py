"""Freeze-set statistics on every reachable pair (y,x)=(d_(i-1),d_i), period(x)=P>=4, periods capped at 2^E.
Z = {x=y=0} (freeze set), A = {dx=0 & dy=0} (aligned set, h-periodic).  C' fails iff Z subset of A iff Z subset Z+h.
Tests H1: Z meets Z+h never; and tabulates |Z|, |Z & (Z+h)|, |Z \ (Z+h)| by (pb,pa)."""
import sys
sys.path.insert(0, '.')
from collections import Counter
from cascade_pairs import expand, minper, succ
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa)
        if n not in seen: seen.add(n); stack.append(n)
def rot(x, P, k): M = (1 << P) - 1; return ((x >> k) | (x << (P - k))) & M
h1_fail = Counter(); zz = Counter(); zm = Counter(); nz = Counter()
for (A_, pa, B_, pb) in seen:
    if pa < 4: continue
    P = pa; h = P >> 1; M = (1 << P) - 1
    x = expand(A_, pa, P); y = expand(B_, pb, P)
    Z = ~x & ~y & M
    Zh = rot(Z, P, h)
    both = Z & Zh
    key = (pb, pa)
    if both: h1_fail[key] += 1
    zz[(key, 'Z&Zh', both.bit_count())] += 1
    zm[(key, 'Z\\Zh', (Z & ~Zh).bit_count())] += 1
    nz[(key, '|Z| mod 4', Z.bit_count() % 4)] += 1
print("H1 (Z disjoint from Z+h) failures by (pb,pa):", dict(h1_fail))
print("|Z & (Z+h)| distribution:", sorted(zz.items()))
print("|Z \\ (Z+h)| distribution:", sorted(zm.items()))
print("|Z| mod 4:", sorted(nz.items()))
