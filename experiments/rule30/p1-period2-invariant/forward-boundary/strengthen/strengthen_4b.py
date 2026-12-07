"""Item 4, follow-up: the instrument's xhat verdict (eventual_period(x, 3000, 2) on M = 8192) accepts
a constant tail of three cells, so its 'period 1, zero block' rows for seeds with a preperiod are
not decisions.  Recompute xhat to M = 16384 for every PROVED seed of strengthen_4.json and demand a
periodic tail of at least 4000 cells; count zero blocks (a zero block would contradict the
eventually-periodic lemma).  Also check the group-A seeds against the trap sweep."""
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.dirname(HERE)
sys.path.insert(0, FB)
from right_seed_margin import pack, right_traces, unpack  # noqa: E402
from right_seed_margin_periodic import xhat_from_rho, longest_zero_run  # noqa: E402

M = 16384
TAIL = 4000


def strict_eventual_period(x, pmax):
    n = len(x)
    for p in range(1, pmax + 1):
        mism = np.nonzero(x[:n - p] != x[p:])[0]
        pre = 0 if len(mism) == 0 else int(mism[-1]) + 1
        if pre <= n - TAIL - p:
            return p, pre
    return None


res = json.load(open(HERE + "/strengthen_4.json"))
proved = [r for r in res if r["verdict"] == "PROVED"]
seeds = np.array([int(r["seed"], 16) for r in proved])
WIDTH = 16
sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
pad = (-len(seeds)) % 64
sbits = np.concatenate([sbits, np.zeros((WIDTH, pad), np.uint8)], axis=1)
r = right_traces(pack(sbits), M)
rho = unpack(r[0::2], len(seeds)).T  # (n, M/2)
out = Counter()
zero = []
rows = []
for i, rr in enumerate(proved):
    p, pre = rr["p"], rr["pre"]
    per = rho[i, pre:pre + p]
    assert np.array_equal(rho[i, pre:], np.tile(per, (M // 2 - pre) // p + 2)[:M // 2 - pre]), (rr["seed"], "trace to k=8192 not periodic as certified")
    x = xhat_from_rho(rho[i], M)
    ep = strict_eventual_period(x, 3000)
    if ep is None:
        out["unresolved"] += 1
        rows.append(dict(seed=rr["seed"], group=rr["group"], p=p, pre=pre, xhat=None))
        continue
    xp, xpre = ep
    block = x[xpre:xpre + xp]
    z = bool(block.sum() == 0)
    out[(xp, z)] += 1
    if z:
        zero.append(rr["seed"])
    rows.append(dict(seed=rr["seed"], group=rr["group"], p=p, pre=pre, xhat_period=xp, xhat_pre=xpre, block_zero=z,
                     block_longest_zero=longest_zero_run(np.concatenate([block, block])), longest_zero=longest_zero_run(x)))
print(f"{len(proved)} PROVED seeds, trace to k = {M // 2} periodic as certified for all; xhat to M = {M} with a periodic tail >= {TAIL} cells:")
print(f"  (xhat period, zero block): count = {sorted(out.items(), key=str)}")
print(f"  zero blocks: {len(zero)} {zero[:10]}")
print(f"  longest zero run of xhat over the PROVED seeds: {max(r['longest_zero'] for r in rows if r.get('xhat_period'))}")
trap = json.load(open(FB + "/shield_traps.json"))["first_entry"]
A = [r for r in proved if r["group"] == "A"]
B = [r for r in proved if r["group"] == "B"]
print(f"  group A PROVED {len(A)}: by trace period {sorted(Counter(r['p'] for r in A).items())}, by (j*, L, J) {sorted(Counter((r['jstar'], r['L'], r['J']) for r in A).items())}, "
      f"already in a trap by t = 4096: {sum(1 for r in A if trap[int(r['seed'], 16)] >= 0)}")
print(f"  group B PROVED {len(B)}: by trace period {sorted(Counter(r['p'] for r in B).items())}, by (j*, L) {sorted(Counter((r['jstar'], r['L']) for r in B).items())}, "
      f"J used {sorted(Counter(r['J'] for r in B).items())}, already in a trap by t = 4096: {sum(1 for r in B if trap[int(r['seed'], 16)] >= 0)}")
B7 = [r for r in B if r["p"] == 7]
print(f"  period-7 PROVED: {[(r['seed'], r['pre'], r['jstar'], r['L'], r['J'], r['states']) for r in B7]}")
new = [r for r in proved if trap[int(r["seed"], 16)] < 0]
print(f"  PROVED seeds not decided by the trap sweep to t = 4096: {len(new)}; decided seeds now {1895 + len(new)}")
json.dump(rows, open(HERE + "/strengthen_4b.json", "w"), indent=1)
