"""Independent check of the determined safe sets D_L with the eight-entry Rule 30 table on cell lists.

Usage: uv run --offline --no-project --with numpy python verify_safe.py WORD L [SAMPLE]
For members of D_L (all, or SAMPLE drawn with a fixed seed) and every exterior word of p cells, evolves the
L + p cells of the window p steps with an explicit list of cells (the drive as left neighbour of cell 1),
reads the visible samples and the next L-prefix, and checks: the samples equal the class pattern, the next
prefix lies in D_L, and its class is the class successor. Closure under every exterior, with a pattern per
class and a deterministic class successor, is what makes membership an all-time certificate.
"""
import sys, json, random
import numpy as np

word = sys.argv[1]; L = int(sys.argv[2]); sample = int(sys.argv[3]) if len(sys.argv) > 3 else 0
w = [int(c) for c in word]; p = len(w); zero = [i for i, b in enumerate(w) if b == 0]
d = np.load(f"D_{word}_L{L}.npz"); lab = d["lab"]; cpat = d["cpat"]; cnext = d["cnext"]
R30 = {(a, b, c): (30 >> (4 * a + 2 * b + c)) & 1 for a in (0, 1) for b in (0, 1) for c in (0, 1)}
members = np.nonzero(lab >= 0)[0]
if sample and sample < len(members):
    members = random.Random(5).sample(list(members), sample)
bad = 0
for u in members:
    u = int(u); c = int(lab[u])
    for z in range(1 << p):
        cells = [(u >> j) & 1 for j in range(L)] + [(z >> j) & 1 for j in range(p)]
        smp = []
        for t in range(p):
            if w[t] == 0: smp.append(cells[0])
            left = [w[t]] + cells[:-1]
            cells = [R30[(left[j], cells[j], cells[j + 1])] for j in range(len(cells) - 1)]
        v = sum(b << j for j, b in enumerate(cells[:L]))
        pat = sum(b << k for k, b in enumerate(smp))
        if pat != cpat[c] or lab[v] < 0 or lab[v] != cnext[c]:
            bad += 1
            if bad < 5: print("FAIL", u, z)
res = dict(word=word, L=L, members_checked=len(members), exteriors=1 << p, failures=bad)
print(json.dumps(res))
with open("verify_safe.jsonl", "a") as f: f.write(json.dumps(res) + "\n")
sys.exit(1 if bad else 0)
