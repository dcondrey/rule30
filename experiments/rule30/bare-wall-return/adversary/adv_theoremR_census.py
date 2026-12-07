"""Exact-orbit check of the Theorem R bounds with this directory's own K20 labels (adv_K20_labels.npy).
Per seed until certified entry: bad samples (x_1(4k)=1) with 20-prefix outside A; blocks and bad
samples in B; separate A stays; H visits h with h outside A (claimed <= 20) and with G(h) outside A
(<= 19). Usage: adv_theoremR_census.py W. Writes adv_theoremR_census_W<W>.json."""
import json
import sys
import time
from multiprocessing import Pool
import numpy as np
from adv_returns import G, inH, certified

LAB = np.load("adv_K20_labels.npy")
A, B, M = 7438, 9191, (1 << 20) - 1
KEYS = ("bad_outside_A", "B_blocks", "B_bad", "A_stays", "H_h_outside_A", "H_Gh_outside_A", "bad_trivial")


def counts(y):
    c = dict.fromkeys(KEYS, 0)
    prevA = False
    while True:
        if certified(y):
            return c
        l = LAB[y & M]
        inA = l == A
        c["A_stays"] += inA and not prevA
        prevA = inA
        if y & 1:
            c["bad_outside_A"] += not inA
            c["bad_trivial"] += l not in (A, B)
            c["B_bad"] += l == B
        c["B_blocks"] += l == B
        g = G(y)
        if inH(y):
            c["H_h_outside_A"] += not inA
            c["H_Gh_outside_A"] += LAB[g & M] != A
        y = g


def work(r):
    mx = {k: (0, None) for k in KEYS}
    for s in range(*r):
        c = counts(s)
        for k, v in c.items():
            if v > mx[k][0]:
                mx[k] = (int(v), s)
    return mx


if __name__ == "__main__":
    W = int(sys.argv[1]); t0 = time.time()
    N, st = 1 << W, 1 << 14
    mx = {k: (0, None) for k in KEYS}
    with Pool(3) as p:
        for r in p.imap_unordered(work, [(a, min(a + st, N)) for a in range(0, N, st)]):
            for k, v in r.items():
                if v[0] > mx[k][0]:
                    mx[k] = v
    out = dict(W=W, maxima={k: dict(value=v, seed=s) for k, (v, s) in mx.items()},
               claims=dict(bad_outside_A_le_19=mx["bad_outside_A"][0] <= 19, B_blocks_le_26=mx["B_blocks"][0] <= 26,
                           B_bad_le_9=mx["B_bad"][0] <= 9, A_stays_le_1=mx["A_stays"][0] <= 1,
                           bad_trivial_le_10=mx["bad_trivial"][0] <= 10, H_h_outside_A_le_20=mx["H_h_outside_A"][0] <= 20),
               seconds=round(time.time() - t0, 1))
    print(json.dumps(out))
    open("adv_theoremR_census_W%d.json" % W, "w").write(json.dumps(out, indent=1) + "\n")
