"""Mass of the most probable zero-set response word as the length grows (sampled).

Run:  uv run --no-project python top_word_mass.py DRIVE [N] [KS...]
"""
import sys
import numpy as np
from response_complexity import words, zt

N = int(sys.argv[2]) if len(sys.argv) > 2 else 1 << 20
KS = [int(x) for x in sys.argv[3:]] or [13, 20, 30, 40, 60]
rng = np.random.default_rng(5)
K = max(KS)
rows = rng.integers(0, 2, size=(N, zt[K - 1] + 3), dtype=np.uint8)
w = words(rows, K)
for k in KS:
    wk = w & ((1 << k) - 1)
    u, c = np.unique(wk, return_counts=True)
    i = np.argmax(c)
    top = format(int(u[i]), f"0{k}b")[::-1]
    print(f"drive {sys.argv[1]} k={k:3d} (t<={zt[k-1]:3d}): distinct {len(u):6d}, top mass {c[i]/N:.4f}, second {np.sort(c)[-2]/N:.4f}, top word {top}", flush=True)
