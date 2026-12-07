"""Greatest pattern-safe invariants S_v of L-cell prefixes at block boundaries, drives 0011 / 0001.

lab[u] = zero-phase pattern v of u (x_1 at each zero phase inside the block, computed under every
one of the 16 exteriors and asserted equal), else -1 once u is removed. Iterate
lab[u] := -1 unless lab[next(u,z)] == lab[u] for every z. The fixed point gives S_v = {lab == v},
each closed under a block for every exterior. Writes labels_<word>_L<L>.npy (int8) and a JSON line.
"""
import sys, time, json
import numpy as np
from common import WORDS, ZERO

word, L = sys.argv[1], int(sys.argv[2])
drive, zero = WORDS[word], ZERO[word]
t0 = time.time()
U = np.uint64
u = np.arange(1 << L, dtype=U)
mask = U((1 << (L + 4)) - 1)
nxt = np.empty((16, 1 << L), dtype=np.uint32)
pat0 = None
for z in range(16):
    row = u | (U(z) << U(L))
    x1 = []
    for c in drive:
        x1.append((row & U(1)).astype(np.int8))
        row = (((row << U(1)) | U(c)) ^ (row | (row >> U(1)))) & mask
    pat = np.zeros(1 << L, dtype=np.int8)
    for i, ph in enumerate(zero):
        pat |= x1[ph] << i
    if pat0 is None: pat0 = pat
    else: assert (pat == pat0).all(), "pattern depends on exterior"
    nxt[z] = (row & U((1 << L) - 1)).astype(np.uint32)
    del row, x1
del u
lab = pat0.copy()
it = 0
while True:
    it += 1
    ok = lab >= 0
    for z in range(16):
        ok &= lab[nxt[z]] == lab
    new = np.where(ok, lab, np.int8(-1))
    if (new == lab).all(): break
    lab = new
closed = all((lab[nxt[z]][lab >= 0] == lab[lab >= 0]).all() for z in range(16))
sizes = {format(v, f"0{len(zero)}b")[::-1]: int((lab == v).sum()) for v in range(1 << len(zero))}
out = dict(word=word, L=L, zero_phases=list(zero), sizes_by_pattern=sizes, total=int((lab >= 0).sum()),
           iterations=it, closure_ok=bool(closed), seconds=round(time.time() - t0, 1))
print(json.dumps(out), flush=True)
np.save(f"labels_{word}_L{L}.npy", lab)
with open("build_safe_sets.jsonl", "a") as f: f.write(json.dumps(out) + "\n")
