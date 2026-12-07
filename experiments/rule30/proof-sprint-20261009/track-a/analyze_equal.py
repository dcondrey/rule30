"""For every reachable pair (y,x)=(d_(i-1),d_i) with both periods P in {32,64}: which of the three local conditions
(a) {dx=1,dy=0} subset {y=1}, (b) {dx=0,dy=1} subset {x=1}, (c) {dx=dy=1} subset {x!=y} fails (dx,dy = half-differences).
All three holding would mean Z_i = {x=y=0} is h-shift invariant (C' failure)."""
import sys
sys.path.insert(0, '.')
from collections import Counter
from cascade_pairs import expand, minper, succ
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]
while stack:
    st = stack.pop(); A, pa, B, pb = st
    for d, p in succ(A, pa, B, pb):
        if p > cap: continue
        n = (d, p, A, pa)
        if n not in seen: seen.add(n); stack.append(n)
def rot(x, P, h): M = (1 << P) - 1; return ((x >> h) | (x << (P - h))) & M
stats = Counter(); wstats = Counter()
for (A, pa, B, pb) in seen:
    if pa < 4: continue
    P = pa; h = P >> 1; M = (1 << P) - 1
    x = expand(A, pa, P); y = expand(B, pb, P)
    dx = x ^ rot(x, P, h); dy = y ^ rot(y, P, h)
    fa = (dx & ~dy & ~y) & M      # (a) fails here
    fb = (~dx & dy & ~x) & M      # (b) fails here
    fc = (dx & dy & ~(x ^ y)) & M # (c) fails here
    key = (pb, pa, fa != 0, fb != 0, fc != 0)
    stats[key] += 1
    if pb == pa:
        wstats[(pa, 'wt dx', dx.bit_count())] += 1
for k, v in sorted(stats.items()): print(k, v)
print(sorted(wstats.items()))
