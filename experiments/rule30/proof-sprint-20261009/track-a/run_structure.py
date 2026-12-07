"""Reachable pair graph at period cap 2^E: cycles within a period level (infinite runs?), run-length distribution."""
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
# cycles within same period: DFS restricted to pa == P
for P in sorted({s[1] for s in seen}):
    nodes = [s for s in seen if s[1] == P and s[3] == P]
    color = {}; cyc = 0
    sys.setrecursionlimit(10000)
    def dfs(u):
        global cyc
        color[u] = 1
        for v in adj[u]:
            if v[1] != P: continue
            c = color.get(v, 0)
            if c == 1: cyc += 1
            elif c == 0: dfs(v)
        color[u] = 2
    for u in nodes:
        if u not in color: dfs(u)
    # run lengths: longest path from an entry pair (pb=P/2,pa=P) staying at period P
    entries = [s for s in seen if s[1] == P and s[3] == P // 2]
    memo = {}
    def longest(u):
        if u in memo: return memo[u]
        best = 0
        for v in adj[u]:
            if v[1] == P and v[3] == P: best = max(best, 1 + longest(v))
        memo[u] = best; return best
    L = Counter(longest(e) for e in entries) if cyc == 0 else None
    print(f"P={P}: equal pairs {len(nodes)}, entries {len(entries)}, back-edges (cycles) {cyc}, longest run from entry: {sorted(L.items()) if L else 'n/a'}")
