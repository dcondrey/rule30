"""(1+x)-adic order ord(d) = min{m : c_m = 1}, c_m = XOR_{t superset of m} d(t) (Sierpinski/Moebius basis), on every
reachable pair with period(x)=P; relation between ord(x), ord(y), ord(x') along in-run edges."""
import sys
sys.path.insert(0, '.')
from collections import Counter, defaultdict
from cascade_pairs import expand, minper, succ
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
def moebius(d, P):
    # c[m] = XOR over t superset of m of d(t): superset-sum transform
    c = [(d >> t) & 1 for t in range(P)]
    b = 1
    while b < P:
        for m in range(P):
            if not (m & b): c[m] ^= c[m | b]
        b <<= 1
    return c
def ordx(d, P):
    c = moebius(d, P)
    return next((m for m in range(P) if c[m]), P)
rel = Counter(); ords = Counter(); hist = Counter()
for u in seen:
    A_, pa, B_, pb = u
    if pa < 8: continue
    P = pa; h = P // 2
    x = expand(A_, pa, P); y = expand(B_, pb, P)
    ox, oy = ordx(x, P), ordx(y, P)
    ords[(P, 'ord x', ox)] += 1
    for v in adj[u]:
        if v[1] != P: continue
        xp = expand(v[0], v[1], P); oxp = ordx(xp, P)
        rel[(P, 'ord x\' vs ord x', 'lt' if oxp < ox else 'eq' if oxp == ox else 'gt')] += 1
        rel[(P, 'ord x\' vs min(ord x, ord y)', 'lt' if oxp < min(ox, oy) else 'eq' if oxp == min(ox, oy) else 'gt')] += 1
        hist[(P, ox, oy, oxp)] += 1
for k, v in sorted(rel.items()): print(k, v)
print(sorted(ords.items()))
print("(P, ord x, ord y, ord x') sample:", sorted(hist.items())[:60])
