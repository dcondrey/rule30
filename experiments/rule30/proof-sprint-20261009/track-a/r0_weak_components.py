"""Is the R0 closure a conserved parity?  In the parity-free R0 automaton at position R (nodes = failure-ok column pairs
on both laps x lower state (rho', flag)), compute the WEAKLY connected components of the failure-ok step graph and test
whether some start s = (u1,u2,L) shares a weak component with its twisted target (u2,u1,L^2).  If never, a GF(2)
invariant exists iff the graph on components joined by twist pairs is bipartite; both are reported.
Usage: python r0_weak_components.py R"""
import sys
R = int(sys.argv[1]); sys.argv = [sys.argv[0], str(R), '0']; sys.path.insert(0, '.')
import two_scale_general as TS
from collections import deque, defaultdict
cols, NC, NL = TS.cols, TS.NC, TS.NL
def succ_states(u1, u2, L):
    rho = (L >> 1) & 1; fl = L & 1; out = []
    for ell in ('.', 'T0', 'T1'):
        if fl == 1 and ell != 'T1': continue
        la = 'T0' if ell == 'T1' else '.'; lb = 'T1'
        l1 = la if rho == 0 else lb; l2 = la if rho == 1 else lb
        v1, _ = TS.upper_step(u1, l1)
        if v1 is None: continue
        v2, _ = TS.upper_step(u2, l2)
        if v2 is None: continue
        rho2 = rho if ell == '.' else rho ^ 1; fl2 = 1 if ell == 'T0' else 0
        out.append((v1, v2, (rho2 << 1) | fl2))
    return out
nodes = [(u1, u2, L) for u1 in range(NC) for u2 in range(NC) for L in range(NL)]
adj = defaultdict(set)
for n in nodes:
    for m in succ_states(*n): adj[n].add(m); adj[m].add(n)
comp = {}; nc = 0
for n in nodes:
    if n in comp: continue
    dq = deque([n]); comp[n] = nc
    while dq:
        x = dq.popleft()
        for y in adj[x]:
            if y not in comp: comp[y] = nc; dq.append(y)
    nc += 1
same = sum(1 for (u1, u2, L) in nodes if (L & 1) == 0 and comp[(u1, u2, L)] == comp[(u2, u1, L ^ 2)])
print(f"R={R}: {len(nodes)} nodes, {nc} weak components; starts sharing a weak component with their twisted target: {same}")
if same == 0:
    # bipartiteness of the component graph under twist pairing
    cg = defaultdict(set)
    for (u1, u2, L) in nodes:
        if (L & 1) == 0: a, b = comp[(u1, u2, L)], comp[(u2, u1, L ^ 2)]; cg[a].add(b); cg[b].add(a)
    color = {}; bip = True
    for c in cg:
        if c in color: continue
        color[c] = 0; dq = deque([c])
        while dq and bip:
            x = dq.popleft()
            for y in cg[x]:
                if y not in color: color[y] = color[x] ^ 1; dq.append(y)
                elif color[y] == color[x]: bip = False
    print(f"  component/twist graph bipartite (a GF(2) conserved parity exists): {bip}")
