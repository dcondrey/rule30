"""Fraction of random tails whose zero-set response under 01 equals 10001 (0100001)^inf through k zero times.

Run:  uv run --no-project python trapped_mass.py [N] [KMAX]
"""
import sys
import numpy as np

N = int(sys.argv[1]) if len(sys.argv) > 1 else 1 << 18
KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 300
drive = [0, 1]
target = [1, 0, 0, 0, 1] + [0, 1, 0, 0, 0, 0, 1] * ((KMAX // 7) + 2)
rng = np.random.default_rng(7)
T = 2 * KMAX
rows = rng.integers(0, 2, size=(N, T + 3), dtype=np.uint8)
alive = np.ones(N, dtype=bool)
k = 0
checkpoints = {20, 40, 60, 80, 100, 150, 200, 250, 300}
for t in range(T):
    b = drive[t % 2]
    if b == 0:
        alive &= (rows[:, 0] == target[k])
        k += 1
        if k in checkpoints:
            print(f"k={k:4d} (t={t:4d}): fraction still matching {alive.mean():.5f}  ({alive.sum()} of {N})", flush=True)
    left = np.concatenate([np.full((N, 1), b, dtype=np.uint8), rows[:, :-1]], axis=1)
    right = np.concatenate([rows[:, 1:], np.zeros((N, 1), dtype=np.uint8)], axis=1)
    rows = left ^ (rows | right)
