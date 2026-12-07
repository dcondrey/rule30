"""Like-for-like comparison for E4: 1,000-seed subsamples of finite seeds of exact width 22.

Usage: uv run --offline --no-project --with numpy python -B e4_finite_compare.py [SUBSAMPLES=200] [SEED=1]
Reads V and E (entry block) from scratch/e1_returns.npz. Writes e4_finite_compare.json: mean entry, mean V,
and the distribution of the maximum entry block over subsamples of 1,000 seeds.
"""
import json
import sys

import numpy as np

S = int(sys.argv[1]) if len(sys.argv) > 1 else 200
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
z = np.load("scratch/e1_returns.npz")
E, V = z["E"][1 << 21:].astype(int), z["V"][1 << 21:].astype(int)
mx = np.array([E[rng.choice(len(E), 1000, replace=False)].max() for _ in range(S)])
out = {"width": 22, "mean_entry": float(E.mean()), "mean_V": float(V.mean()),
       "subsample_max_entry": {"min": int(mx.min()), "median": float(np.median(mx)), "max": int(mx.max())},
       "share_subsamples_max_le_77": float((mx <= 77).mean())}
json.dump(out, open("e4_finite_compare.json", "w"), indent=1)
print(out)
