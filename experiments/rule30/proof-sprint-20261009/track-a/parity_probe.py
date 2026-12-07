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
def rot(x, P, k): M = (1 << P) - 1; k %= P; return ((x >> k) | (x << (P - k))) & M
tab = Counter(); dbl = Counter()
for (A_, pa, B_, pb) in seen:
    if pa < 4: continue
    P = pa; h = P >> 1; M = (1 << P) - 1
    x = expand(A_, pa, P); y = expand(B_, pb, P)
    Z = ~x & ~y & M
    doubles = Z.bit_count() & 1
    nx = (P - x.bit_count()) & 1; ny = (P - y.bit_count()) & 1; nxy = (x & y).bit_count() & 1
    tab[(pb, pa, 'Nx', nx, 'Ny', ny, 'xy', nxy, 'dbl', doubles)] += 1
    dbl[(pb, pa, 'doubles', doubles)] += 1
for k, v in sorted(tab.items()): print(k, v)
print(sorted(dbl.items()))
