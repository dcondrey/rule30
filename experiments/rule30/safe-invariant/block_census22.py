"""Full list of width-W seeds whose 28-prefix never enters lift(S20) union T28 by the horizon.

Same logic as entry_census28.py (bit-sliced over seeds), run in lane chunks to bound memory,
and writing every non-entering seed, not just the first 20. Output block_census_W<W>.json.
"""
import sys, json, time
import numpy as np
U = np.uint64; ALL = U(0xFFFFFFFFFFFFFFFF)
S = np.load("safe_L20.npy"); T28 = np.array(json.load(open("combined_W16.json"))["T28"], dtype=np.int64)
W, T, CH = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 4
sys.path.insert(0, "../periodic-orbits")
from census_bitsliced import seed_cells
t0 = time.time()
total = max(1, (1 << W) // 64)
rows = (T + W) // 2 + W + 30
weights = (1 << np.arange(28)).astype(np.int64)
c = [0, 1, 1, 1]
never_all, latest, argmax = [], -1, -1
for ch in range(CH):
    lo, hi_l = ch * total // CH, (ch + 1) * total // CH
    cells, lanes = seed_cells(W, lo, hi_l)
    cur = np.zeros((rows, lanes), dtype=U)
    for i, a in enumerate(cells): cur[i] = a
    entry = np.full(lanes * 64, -1, dtype=np.int64)
    for t in range(T):
        if t % 4 == 0:
            bits = np.unpackbits(cur[0:28].view(np.uint8).reshape(28, lanes, 8), axis=2, bitorder="little").reshape(28, lanes * 64)
            idx = (bits.astype(np.int64) * weights[:, None]).sum(axis=0)
            newly = (entry < 0) & (S[idx & ((1 << 20) - 1)] | np.isin(idx, T28))
            entry[newly] = t
        hi = min(W + t + 1, rows - 2)
        left = np.empty((hi, lanes), dtype=U); left[0] = ALL if c[t % 4] else U(0); left[1:hi] = cur[0:hi - 1]
        cur[0:hi] = left ^ (cur[0:hi] | cur[1:hi + 1])
    base = lo * 64
    nv = np.nonzero(entry < 0)[0]
    never_all += [int(base + s) for s in nv]
    if entry.max() > latest: latest, argmax = int(entry.max()), int(base + entry.argmax())
    print(f"chunk {ch} done never={len(nv)} {time.time() - t0:.0f}s", flush=True)
never_all = [s for s in never_all if s < (1 << W)]
out = dict(W=W, T=T, seeds=1 << W, never_entered=len(never_all), latest_entry=latest, argmax=argmax,
           never_list=never_all, seconds=round(time.time() - t0, 1))
print({k: v for k, v in out.items() if k != "never_list"}, out["never_list"][:20])
json.dump(out, open(f"block_census_W{W}.json", "w"))
