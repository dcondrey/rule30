"""Run position (levels since the doubling into period P) for each reachable pair, and statistics by position."""
import sys
sys.path.insert(0, '.')
from collections import Counter, defaultdict, deque
from cascade_pairs import expand, minper, succ
E = int(sys.argv[1]); cap = 1 << E
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
def rot(x, P, k): M = (1 << P) - 1; k %= P; return ((x >> k) | (x << (P - k))) & M
# position: entry pairs (pb=P/2, pa=P) have position 0; successors at same period get +1 (positions may be non-unique: record set)
pos = defaultdict(set)
for s in seen:
    if s[1] >= 4 and s[3] == s[1] // 2: pos[s].add(0)
q = deque(k for k in pos)
while q:
    u = q.popleft()
    for v in adj[u]:
        if v[1] == u[1] and v[3] == v[1]:
            new = {p + 1 for p in pos[u]} - pos[v]
            if new: pos[v] |= new; q.append(v)
stats = Counter()
for s, ps in pos.items():
    A_, pa, B_, pb = s; P = pa; h = P >> 1; M = (1 << P) - 1
    x = expand(A_, pa, P); y = expand(B_, pb, P)
    Z = ~x & ~y & M; aligned = (Z & rot(Z, P, h)).bit_count()
    dy = y ^ rot(y, P, h)
    for p in ps:
        stats[(P, p, 'aligned>0', aligned > 0, 'dy const', dy in (0, M))] += 1
for k, v in sorted(stats.items()): print(k, v)
print("pairs with multiple run positions:", sum(1 for ps in pos.values() if len(ps) > 1))
