import sys
sys.path.insert(0, '.')
from collections import defaultdict
import gap_automaton as G
from cascade_pairs import expand, succ
R = G.R; P = int(sys.argv[2]); h = P // 2
start = (1, 1, 0, 1); seen = {start}; stack = [start]; adj = defaultdict(list)
while stack:
    st = stack.pop(); A_, pa, B_, pb = st
    for d, p in succ(A_, pa, B_, pb):
        if p > P: continue
        n = (d, p, A_, pa); adj[st].append(n)
        if n not in seen: seen.add(n); stack.append(n)
entries = [s for s in seen if s[1] == P and s[3] == h]
shown = 0
def walk(path):
    global shown
    levels = [expand(path[0][2], path[0][3], P)] + [expand(s[0], s[1], P) for s in path]
    dj = levels[1]
    rho = [(dj >> t) & 1 for t in range(h)]
    def tr(d, r): return [(d >> (t + ((rho[t] ^ r) * h))) & 1 for t in range(h)]
    mus = [tr(d, 0) for d in levels]; nus = [tr(d, 1) for d in levels]
    T = [((dj >> t) ^ (dj >> ((t + 1) % P))) & 1 for t in range(h)]
    beta = [levels[0] >> t & 1 for t in range(h)]
    dj2 = [(levels[0] >> t) & 1 for t in range(h)]  # d_(j-1) ; need d_(j-2) too: path[0] has only d_(j-1); get from parent? skip
    def col(tracks, t): return sum(tracks[2 + i][t] << i for i in range(R))
    for t in range(h):
        mu, nu = col(mus, t), col(nus, t); mu2, nu2 = col(mus, (t + 1) % h), col(nus, (t + 1) % h)
        if T[t]:
            am, an = G.advance(mu, 0, beta[t]), G.advance(nu, 1, beta[t]); pred = (an, am)
        else:
            pred = (G.advance(mu, 0, 0), G.advance(nu, 1, 0))
        if pred != (mu2, nu2):
            if shown < 3:
                print(f"t={t} T={T[t]} beta={beta[t]} mu={mu:0{R}b} nu={nu:0{R}b} actual next ({mu2:0{R}b},{nu2:0{R}b}) predicted ({pred[0]:0{R}b},{pred[1]:0{R}b})")
                print("   mu_j-1..j+R at t:", [m[t] for m in mus], " nu:", [n[t] for n in nus], " at t+1:", [m[(t+1)%h] for m in mus], [n[(t+1)%h] for n in nus])
                shown += 1
            return
def rec(path):
    if len(path) == R + 1: walk(path); return
    for v in adj[path[-1]]:
        if v[1] == P and v[3] == P: rec(path + [v])
for e in entries: rec([e])
