"""Sampled rigidity: response prefixes whose sampled continuations to K are all identical.

Run:  uv run --no-project python rigid_sampled.py DRIVE [K] [N] [K0MAX]
"""
import sys
import numpy as np
from response_complexity import words, zt

K = int(sys.argv[2]) if len(sys.argv) > 2 else 30
N = int(sys.argv[3]) if len(sys.argv) > 3 else 1 << 20
K0MAX = int(sys.argv[4]) if len(sys.argv) > 4 else 14
rng = np.random.default_rng(3)
bits = zt[K - 1] + 1
rows = rng.integers(0, 2, size=(N, bits + 2), dtype=np.uint8)
w = words(rows, K)
print(f"drive {sys.argv[1]}: K={K} (t<={zt[K-1]}), N={N} random tails, distinct K-words seen {len(np.unique(w))}")
print(" k0  words-seen  rigid-to-K(sampled)  min samples among rigid")
for k0 in range(2, K0MAX + 1):
    pre = w & ((1 << k0) - 1)
    pairs, pc = np.unique(np.stack([pre, w], axis=1), axis=0, return_counts=True)
    pres, cnt = np.unique(pairs[:, 0], return_counts=True)
    rigid_pre = pres[cnt == 1]
    if len(rigid_pre):
        support = {int(a): int(c) for a, c in zip(pairs[:, 0], pc) if a in set(rigid_pre.tolist())}
        mins = min(support.values())
    else:
        mins = 0
    shown = " ".join(format(int(a), f"0{k0}b")[::-1] for a in rigid_pre[:4])
    print(f" {k0:2d}   {len(pres):6d}      {len(rigid_pre):6d}              {mins}   {shown}")
