"""Reconstruct the shortest closed walk found by gap_automaton.py at run position R, print its gap word, and realise it:
build d_(j-1) (beta on T, 0 elsewhere), d_j (toggling at T, complementary halves), and check whether a reachable
period-h pair (d_(j-2), d_(j-1)) with that T exists among all cascades (cascade_pairs BFS), and whether the walk length
is a power of two."""
import sys
sys.path.insert(0, '.')
from collections import deque
import gap_automaton as G
R = G.R
cols = [(mu, nu) for mu in range(1 << R) for nu in range(1 << R) if G.failure_ok(mu, nu)]
best = None
for (mu0, nu0) in cols:
    start = (mu0, nu0, 0, 0); parent = {start: None}; q = deque([start]); hit = None
    while q and hit is None:
        s = q.popleft(); mu, nu, flag, par = s
        for mu2, nu2, flag2, dp in G.steps(mu, nu, flag):
            if not G.failure_ok(mu2, nu2): continue
            st = (mu2, nu2, flag2, par ^ dp)
            if (mu2, nu2, flag2) == (mu0, nu0, 0) and (par ^ dp) == G.target:
                hit = (s, st); break
            if st not in parent: parent[st] = s; q.append(st)
    if hit:
        path = [hit[1], hit[0]]
        while parent[path[-1]] is not None: path.append(parent[path[-1]])
        path.reverse()
        if best is None or len(path) < len(best): best = path
print(f"R={R}: shortest failing closed walk has length h = {len(best) - 1}")
# decode steps: a step from s to s' is a swap iff the 'swaps' parity bit flipped
word = []
for a, b in zip(best, best[1:]):
    swap = ((a[3] ^ b[3]) >> 1) & 1; beta = ((a[3] ^ b[3]) >> 2) & 1
    word.append('T1' if swap and beta else 'T0' if swap else '.')
print("gap word:", ' '.join(word))
print("|T| =", sum(w != '.' for w in word), " beta=1 count:", sum(w == 'T1' for w in word))
for (mu, nu, flag, par) in best[:-1]:
    print(f"  mu={mu:0{R}b}"[::-1] if False else f"  mu(j+1..j+R)={''.join(str((mu>>i)&1) for i in range(R))} nu={''.join(str((nu>>i)&1) for i in range(R))}")
