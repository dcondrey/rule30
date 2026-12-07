"""First time 4k at which the 20-cell prefix of RHP(R, 0111) enters the safe set, for every seed of width W.

Bit-sliced over seeds as in ../periodic-orbits/census_bitsliced.py. Entry at time 4k proves
x_1(4k') = 0 for every k' >= k for that seed (safe-set closure), so a seed that enters has a
proof of zero-phase settling. Prints the number of seeds that never enter by the horizon, the
latest entry, and up to 20 non-entering seeds.
"""
import sys, json
import numpy as np
U = np.uint64; ALL = U(0xFFFFFFFFFFFFFFFF)
S = np.load("safe_L20.npy"); T28 = np.array(json.load(open("combined_W16.json"))["T28"], dtype=np.int64)
W, T = int(sys.argv[1]), int(sys.argv[2])
sys.path.insert(0, "../periodic-orbits")
from census_bitsliced import seed_cells
nseeds = 1 << W
cells, lanes = seed_cells(W)
rows = (T + W) // 2 + W + 30
cur = np.zeros((rows, lanes), dtype=U)
for i, a in enumerate(cells): cur[i] = a
entry = np.full(lanes * 64, -1, dtype=np.int64)
weights = (1 << np.arange(28)).astype(np.int64)
c = [0, 1, 1, 1]
for t in range(T):
    if t % 4 == 0:
        bits = np.unpackbits(cur[0:28].view(np.uint8).reshape(28, lanes, 8), axis=2, bitorder="little").reshape(28, lanes * 64)
        idx = (bits.astype(np.int64) * weights[:, None]).sum(axis=0)
        newly = (entry < 0) & (S[idx & ((1 << 20) - 1)] | np.isin(idx, T28))
        entry[newly] = t
    hi = min(W + t + 1, rows - 2)
    left = np.empty((hi, lanes), dtype=U); left[0] = ALL if c[t % 4] else U(0); left[1:hi] = cur[0:hi - 1]
    cur[0:hi] = left ^ (cur[0:hi] | cur[1:hi + 1])
entry = entry[:nseeds]
never = np.nonzero(entry < 0)[0]
out = dict(W=W, T=T, seeds=nseeds, never_entered=int(len(never)), latest_entry=int(entry.max()),
           argmax=int(entry.argmax()), never_list=[int(s) for s in never[:20]])
print(out)
json.dump(out, open(f"entry28_W{W}.json", "w"))
