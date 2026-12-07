"""Does an injection from run steps to source 2-tokens exist combinatorially?
For hard-core W, tail c, forced word Q = shi.run's forced symbols, step j's cut is
cut_j(W') = Endpoint(W' + Q[:j]).peek(Q[j]).diagonal[n]. D_j = {i : flipping W_i changes cut_j}.
Match steps j to positions i in D_j with W_i = 2 (distinct). Report min over words of (matching - run)."""
import sys
sys.path.insert(0, "experiments/rule30/p1-period2-invariant")
import seam_history_inheritance as shi
from psi_kernel import Endpoint
def s(t): return "".join(map(str, t))
def words(n):
    out = []
    def rec(w):
        if len(w) == n: out.append(tuple(w)); return
        for x in (1, 2):
            if x == 1 and w and w[-1] == 1: continue
            rec(w + [x])
    rec([]); return out
def endpoint(seq):
    e = Endpoint()
    for x in seq: e.append(x)
    return e
def cut(Wp, Q, j, n):
    e = endpoint(tuple(Wp) + tuple(Q[:j]))
    return e.peek(Q[j])[1][n]
def max_matching(adj, nsteps):
    match_pos = {}
    def try_step(j, seen):
        for i in adj[j]:
            if i in seen: continue
            seen.add(i)
            if i not in match_pos or try_step(match_pos[i], seen):
                match_pos[i] = j
                return True
        return False
    return sum(1 for j in range(nsteps) if try_step(j, set()))
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 14
for n in range(8, NMAX + 1):
    worst = {2: (99, None), 3: (99, None)}
    dep_sizes = {2: [], 3: []}
    for W in words(n):
        e = endpoint(W)
        for c in (2, 3):
            r, Q = shi.run(e, W, n, c, "wide", n + 4)
            if r == 0: continue
            adj = []
            for j in range(r):
                base = cut(W, Q, j, n)
                assert base == c
                D = [i for i in range(n) if cut(W[:i] + (3 - W[i],) + W[i + 1:], Q, j, n) != c]
                dep_sizes[c].append(len(D))
                adj.append([i for i in D if W[i] == 2])
            m = max_matching(adj, r)
            if m - r < worst[c][0]:
                worst[c] = (m - r, (s(W), r, m, [sorted(a) for a in adj]))
    for c in (2, 3):
        ds = dep_sizes[c]
        print(f"n={n} c={c}: min(matching - run) = {worst[c][0]} at W={worst[c][1][0]} run={worst[c][1][1]} matching={worst[c][1][2]} | mean |D_j| = {sum(ds)/len(ds):.1f}, min {min(ds)}")
        if worst[c][0] < 0:
            print("      2-token adjacency per step:", worst[c][1][3])
