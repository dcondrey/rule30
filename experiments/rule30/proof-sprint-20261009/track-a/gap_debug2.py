import sys
sys.path.insert(0, '.')
from collections import defaultdict, Counter
import gap_automaton as G
from cascade_pairs import expand, succ
R = G.R; P = int(sys.argv[2]); h = P // 2
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list); parent = {}
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > P: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); parent[n] = st; stack.append(n)
entries = [s for s in seen if s[1] == P and s[3] == h]
stats = Counter()
def walk(path):
    levels = [expand(path[0][2], path[0][3], P)] + [expand(s[0], s[1], P) for s in path]
    dj = levels[1]
    T = [((dj >> t) ^ (dj >> ((t + 1) % P))) & 1 for t in range(h)]
    beta = [levels[0] >> t & 1 for t in range(h)]
    after_T0 = Counter()
    for t in range(h):
        if T[t] and beta[t] == 0:
            nt = (t + 1) % h
            after_T0['T1' if T[nt] and beta[nt] else 'T0' if T[nt] else '.'] += 1
    stats['|T| odd'] += sum(T) % 2 == 1
    stats['beta1 even'] += sum(beta) % 2 == 0
    for k, v in after_T0.items(): stats['after T0: ' + k] += v
    # freeze parities
    rho = [(dj >> t) & 1 for t in range(h)]
    def tr(d, r): return [(d >> (t + ((rho[t] ^ r) * h))) & 1 for t in range(h)]
    mus = [tr(d, 0) for d in levels]; nus = [tr(d, 1) for d in levels]
    for i in range(1, R):
        z = sum(int(mus[1+i][t] == 0 and mus[i][t] == 0) + int(nus[1+i][t] == 0 and nus[i][t] == 0) for t in range(h))
        stats[f'|Z_(j+{i})| even'] += z % 2 == 0
    stats['runs'] += 1
def rec(path):
    if len(path) == R + 1: walk(path); return
    for v in adj[path[-1]]:
        if v[1] == P and v[3] == P: rec(path + [v])
for e in entries: rec([e])
print(dict(stats))
