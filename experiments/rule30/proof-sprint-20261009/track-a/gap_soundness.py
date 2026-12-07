"""Soundness of gap_automaton: every reachable run at period P (all cascades with periods <= P) must be a closed
walk of the automaton at each run position R: each position's transition is one produced by steps(), and the
accumulated parity equals target.  Usage: python gap_soundness.py R P"""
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
# enumerate runs: from an entry pair (pb=h, pa=P) follow R successors at period P
entries = [s for s in seen if s[1] == P and s[3] == h]
checked = bad = 0
def walk(path):
    """path: list of pairs (d_(j-1),d_j), (d_j,d_(j+1)), ..., length R+1 -> levels d_(j-1)..d_(j+R)"""
    global checked, bad
    levels = [expand(path[0][2], path[0][3], P)] + [expand(s[0], s[1], P) for s in path]
    dj = levels[1]; M = (1 << P) - 1
    rho = [(dj >> t) & 1 for t in range(h)]
    def tr(d, r): return [(d >> (t + ((rho[t] ^ r) * h))) & 1 for t in range(h)]
    mus = [tr(d, 0) for d in levels]; nus = [tr(d, 1) for d in levels]
    T = [((dj >> t) ^ (dj >> ((t + 1) % P))) & 1 for t in range(h)]
    beta = [levels[0] >> t & 1 for t in range(h)]
    def col(tracks, t): return sum(tracks[2 + i][t] << i for i in range(R))   # levels j+1..j+R
    # rotate so that the walk starts right after a T1 position (then flag starts and ends at 0)
    t1 = next(t for t in range(h) if T[t] and beta[t])
    order = [(t1 + 1 + k) % h for k in range(h)]
    par = 0; flag = 0
    for t in order:
        mu, nu = col(mus, t), col(nus, t); mu2, nu2 = col(mus, (t + 1) % h), col(nus, (t + 1) % h)
        opts = list(G.steps(mu, nu, flag))
        want_swap = T[t]; want_beta = beta[t]
        match = None
        for (m2, n2, f2, dp) in opts:
            is_swap = (dp >> 1) & 1; b = (dp >> 2) & 1
            if (m2, n2) == (mu2, nu2) and is_swap == want_swap and (not is_swap or b == want_beta):
                match = (f2, dp); break
        if match is None:
            bad += 1; return
        flag = match[0]; par ^= match[1]
    checked += 1
    if par != G.target or flag != 0: bad += 1
def rec(path):
    if len(path) == R + 1: walk(path); return
    for v in adj[path[-1]]:
        if v[1] == P and v[3] == P: rec(path + [v])
for e in entries: rec([e])
print(f"R={R} P={P}: runs checked {checked}, mismatches {bad}")
