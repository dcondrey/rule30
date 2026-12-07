"""Gap statistics of long drive-01 response traces produced by `census01 list`.

For each seed: census01's period verdict (least p <= PMAX with the last K/2 symbols p-periodic),
the return-gap counts (distance between consecutive ones of rho), the block of the last gap of
length 2 or 4, and, after it, the distribution of the number m of 5-gaps between consecutive
3-gaps. The first 3000 symbols of the first three seeds are re-checked against Python integers.

usage: uv run --offline --no-project --with numpy python long01.py REC.bin TRACE.bin K PMAX OUT.json
"""
import json
import sys

import numpy as np

from records01 import load, trace


def main():
    rec, tr, K, pmax, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    r = load(rec)
    t = np.fromfile(tr, dtype="<u8").reshape(len(r), K // 64)
    res = {"K_blocks": K, "PMAX": pmax,
           "criterion": "least p <= PMAX with rho_k = rho_(k+p) for all k in [K/2, K-p)", "seeds": []}
    for i, x in enumerate(r):
        bits = np.unpackbits(t[i].view(np.uint8), bitorder="little")
        if i < 3:
            assert list(bits[:3000]) == trace(int(x["seed"]), 3000)
        ones = np.flatnonzero(bits)
        gaps = np.diff(ones)
        odd = np.flatnonzero((gaps == 2) | (gaps == 4))
        g = gaps[(odd[-1] + 1) if len(odd) else 0:]
        three = np.flatnonzero(g == 3)
        m = np.diff(three) - 1
        res["seeds"].append({
            "seed": hex(int(x["seed"])), "period": int(x["period"]), "preperiod": int(x["preperiod"]),
            "ones_density": float(x["ones"]) / K,
            "gap_counts": {int(k): int((gaps == k).sum()) for k in np.unique(gaps)},
            "last_gap_2_or_4_at_block": int(ones[odd[-1]]) if len(odd) else None,
            "last_gap_3_at_block": int(ones[three[-1]]) if len(three) else None,
            "fives_between_threes": {int(k): int((m == k).sum()) for k in np.unique(m)},
        })
    json.dump(res, open(out, "w"), indent=1)
    for s in res["seeds"]:
        print(s["seed"], "period", s["period"], "gaps", s["gap_counts"], "last 2/4 at", s["last_gap_2_or_4_at_block"],
              "last 3 at", s["last_gap_3_at_block"])


if __name__ == "__main__":
    main()
