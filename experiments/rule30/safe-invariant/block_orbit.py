"""Space-time-periodic orbits of the 0111-driven right half-line with column 1 alternating.

Pair graph of periodic_orbits.py at period P: node (a, b) = consecutive P-bit cyclic columns,
bit t = cell at time t. Start (c, x1) with c = drive, x1(t) = t mod 2 (zero at every zero time).
Reports the reachable/alive pair graph, branching of alive nodes, and the columns of every
infinite path (listed when the alive subgraph has out-degree 1 everywhere after some depth).
"""
import json, sys
from collections import deque
sys.path.insert(0, "../periodic-orbits")
from periodic_orbits import consistent, successors

P = int(sys.argv[1]) if len(sys.argv) > 1 else 8
c = sum((0, 1, 1, 1)[t % 4] << t for t in range(P))
x1 = sum((t % 2) << t for t in range(P))
assert consistent(c, x1, P)
start = (c, x1)
succ, seen, q = {}, {start}, deque([start])
while q:
    a, b = q.popleft()
    succ[(a, b)] = [(b, d) for d in successors(a, b, P)]
    for n in succ[(a, b)]:
        if n not in seen: seen.add(n); q.append(n)
alive = set(seen); ch = True
while ch:
    ch = False
    for n in list(alive):
        if not any(m in alive for m in succ[n]): alive.discard(n); ch = True
print("P", P, "reachable", len(seen), "alive", len(alive), "start alive", start in alive)
outdeg = {n: [m for m in succ[n] if m in alive] for n in alive}
print("alive out-degree histogram", {d: sum(1 for n in alive if len(outdeg[n]) == d) for d in range(5)})
# depth-wise: number of distinct alive column words reachable at depth k
layer = {start}; cols_by_depth = []
for k in range(40):
    cols_by_depth.append(sorted({n[1] for n in layer}))
    layer = {m for n in layer for m in outdeg[n]}
print("distinct alive column values by depth 1..40:", [len(x) for x in cols_by_depth])
json.dump(dict(P=P, reachable=len(seen), alive=len(alive), cols_by_depth=cols_by_depth,
               edges={f"{a},{b}": [m[1] for m in outdeg[(a, b)]] for (a, b) in alive}),
          open(f"block_orbit_P{P}.json", "w"))
