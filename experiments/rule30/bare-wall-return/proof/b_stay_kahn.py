"""Independent check of b_stay.py at window 32: Kahn topological peel of the B-prefixed graph
(plain Python ints for the block map). Confirms acyclicity and the longest stay / most bad."""
import json
from collections import deque
from pathlib import Path

import numpy as np

from lib import G

HERE = Path(__file__).resolve().parent
lab = np.load(HERE / "K20_scc_labels.npy")
info = json.loads((HERE / "K20_height.json").read_text())
S = np.load(HERE.parents[1] / "safe-invariant" / "safe_L20.npy").astype(bool)
Bset = set(int(x) for x in np.flatnonzero((lab == info["label_B"]) & ~S))
L = 32; M = (1 << L) - 1
states = [b | (x << 20) for b in Bset for x in range(1 << 12)]
idx = {s: i for i, s in enumerate(states)}
succ = [[] for _ in states]
indeg = [0] * len(states)
for i, s in enumerate(states):
    for e in range(16):
        t = G(s | (e << L)) & M
        j = idx.get(t)
        if j is not None:
            succ[i].append(j); indeg[j] += 1
q = deque(i for i, d in enumerate(indeg) if d == 0)
order = []
while q:
    i = q.popleft(); order.append(i)
    for j in succ[i]:
        indeg[j] -= 1
        if indeg[j] == 0:
            q.append(j)
acyclic = len(order) == len(states)
lp = [1] * len(states); lb = [states[i] & 1 for i in range(len(states))]
for i in reversed(order):
    for j in succ[i]:
        lp[i] = max(lp[i], lp[j] + 1); lb[i] = max(lb[i], lb[j] + (states[i] & 1))
out = dict(states=len(states), acyclic=acyclic, longest_stay=max(lp), most_bad=max(lb))
print(out)
