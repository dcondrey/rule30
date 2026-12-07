"""The empty seed under drive 01: its zero-set response as a {3,5} gap word, and the word's subword complexity.

Run:  uv run --no-project python empty_seed_gaps.py [T] [NMAX]
"""
import sys
import numpy as np

T = int(sys.argv[1]) if len(sys.argv) > 1 else 1 << 14
NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 40
drive = [0, 1]
row = np.zeros(T + 3, dtype=np.uint8)
resp = []
for t in range(T):
    b = drive[t % 2]
    if b == 0:
        resp.append(int(row[0]))
    left = np.concatenate([[b], row[:-1]])
    right = np.concatenate([row[1:], [0]])
    row = left ^ (row | right)
resp = np.array(resp, dtype=np.uint8)
ones = np.flatnonzero(resp)
gaps = np.diff(ones)
vals, cnt = np.unique(gaps, return_counts=True)
print(f"T={T}: {len(resp)} zero-time responses, {len(ones)} ones; gap values and counts: {dict(zip(vals.tolist(), cnt.tolist()))}")
g = "".join("a" if x == 3 else "b" if x == 5 else "?" for x in gaps)
print("first 120 gaps (a=3, b=5):", g[:120])
print("subword complexity of the gap word p(n), n=1..NMAX:")
pc = []
for n in range(1, NMAX + 1):
    pc.append(len({g[i:i + n] for i in range(len(g) - n + 1)}))
print(" ", pc)
print("  p(n)-n:", [p - n for n, p in enumerate(pc, 1)])
# run-length structure of b's between a's
runs = [len(x) for x in g.split("a") if True]
rv, rc = np.unique(runs, return_counts=True)
print("lengths of b-runs between consecutive a's (count):", dict(zip(rv.tolist(), rc.tolist())))
