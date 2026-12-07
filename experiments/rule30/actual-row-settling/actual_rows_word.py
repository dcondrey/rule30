"""Actual lone-seed right halves driven by a hypothetical periodic centre word, all phases.

Same construction and criterion as actual_rows_01.py for an arbitrary drive word.

Run:  uv run --no-project python actual_rows_word.py WORD [K] [t0 list...]
"""
import sys
import numpy as np
from actual_rows_01 import lone_seed_rows, classify

word = [int(ch) for ch in sys.argv[1]]
p = len(word)
K = int(sys.argv[2]) if len(sys.argv) > 2 else 8192
T0S = [int(x) for x in sys.argv[3:]] or [64, 256, 512, 1024, 2048, 3072]
rng = np.random.default_rng(29)


def response(seed, phase, K):
    nz = sum(1 for b in word if b == 0)
    T = (K // nz + 2) * p
    row = np.concatenate([seed.astype(np.uint8), np.zeros(T + 3, dtype=np.uint8)])
    out = []
    for t in range(T):
        b = word[(t + phase) % p]
        if b == 0:
            out.append(row[0])
        left = np.concatenate([[b], row[:-1]])
        right = np.concatenate([row[1:], [0]])
        row = left ^ (row | right)
    return np.array(out[:K], dtype=np.uint8)


rows, c0 = lone_seed_rows(max(T0S))
print(f"drive {sys.argv[1]}: K={K} zero times; classes by least p<=64 on the second half")
for t0 in T0S:
    seed = rows[t0][c0 + 1:c0 + 1 + t0]
    cls = [classify(response(seed, ph, K)) for ph in range(p)]
    r = np.zeros(t0, dtype=np.uint8)
    r[rng.choice(t0, size=int(seed.sum()), replace=False)] = 1
    ctrl = classify(response(r, 0, K))
    print(f"  t0={t0:5d}: " + " | ".join(f"ph{ph} {c}" for ph, c in enumerate(cls)) + f" || random ph0 {ctrl}", flush=True)
