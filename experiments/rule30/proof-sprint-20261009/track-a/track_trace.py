"""Track picture of a run at period P=2h: find a longest in-run path in the reachable pair graph at period P, then
print, for each level i in the run, the tracks mu_i(t)=d_i(t+rho(t)h), nu_i(t)=d_i(t+(1-rho(t))h) on Z/h where
rho(t)=d_j(t) (row in which the doubling level d_j is 0), the swap set T (toggles of d_j), and the two freeze sets
Zmu_i={mu_i=mu_(i-1)=0}, Znu_i (C' fails at i+1 iff Zmu_i == Znu_i)."""
import sys
sys.path.insert(0, '.')
from collections import defaultdict
from cascade_pairs import expand, minper, succ
P = int(sys.argv[1]); E = P.bit_length() - 1; cap = P; h = P // 2
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > cap: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
memo = {}
def longest(u):
    if u in memo: return memo[u]
    best = (0, None)
    for v in adj[u]:
        if v[1] == P and v[3] == P:
            L, _ = longest(v)
            if L + 1 > best[0]: best = (L + 1, v)
    memo[u] = best; return best
entries = [s for s in seen if s[1] == P and s[3] == h]
e = max(entries, key=lambda s: longest(s)[0])
path = [e]
while longest(path[-1])[1] is not None: path.append(longest(path[-1])[1])
print(f"P={P}: longest run {len(path)-1} after entry")
levels = [expand(e[2], e[3], P)] + [expand(s[0], s[1], P) for s in path]   # d_(j-1), d_j, d_(j+1), ...
dj = levels[1]; M = (1 << P) - 1
rho = [(dj >> t) & 1 for t in range(h)]            # row where d_j is 0: if d_j(t)=0 row 0 else row 1
def track(d, r):  # r=0 -> mu, r=1 -> nu
    return [(d >> (t + ((rho[t] ^ r) * h))) & 1 for t in range(h)]
T = [(((dj >> t) ^ (dj >> ((t + 1) % P))) & 1) for t in range(h)]
w = lambda bits: ''.join(str(b) for b in bits)
print("T    ", w(T), f"|T|={sum(T)}")
print("d_j-1", w(track(levels[0], 0)), "(background, both rows)")
prev = None
for i, d in enumerate(levels[1:], start=0):
    mu, nu = track(d, 0), track(d, 1)
    if prev:
        zmu = [int(mu[t] == 0 and prev[0][t] == 0) for t in range(h)]
        znu = [int(nu[t] == 0 and prev[1][t] == 0) for t in range(h)]
        print(f"      Zmu {w(zmu)}  Znu {w(znu)}  {'IDENTICAL' if zmu == znu else ''}")
    print(f"j+{i:<2d} mu {w(mu)}  nu {w(nu)}")
    prev = (mu, nu)
