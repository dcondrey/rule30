"""Soundness check of adv_lib.certified on real trajectories: after certified entry, b stays 0.

Every seed y < 2^22 whose entry certificate is a pumped family C_m, plus 50000 random seeds whose
certificate is S20, is run 300 blocks past its entry block; any b = 1 there is a failure.
Writes adv_entry_final.json.
"""
import json
import random
import sys
from multiprocessing import Pool

from adv_lib import HERE, G, certified

W, AFTER = 22, 300


def scan(lo):
    cm, s20 = [], []
    for y in range(lo, lo + (1 << 16)):
        z, k = y, 0
        while True:
            why = certified(z)
            if why:
                break
            z, k = G(z), k + 1
        (cm if why != "S20" else s20).append((y, k, z, why))
    return cm, s20


def tail(item):
    y, k, z, why = item
    for j in range(AFTER):
        if z & 1:
            return dict(seed=y, entry=k, cert=why, bad_at=k + j)
        z = G(z)
    return None


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    rng = random.Random(22)
    with Pool(workers) as pool:
        cm, s20 = [], []
        for a, b in pool.imap_unordered(scan, range(0, 1 << W, 1 << 16)):
            cm += a
            s20 += [t for t in b if rng.random() < 50000 / (1 << W)]
        fails = [r for r in pool.map(tail, cm + s20, chunksize=256) if r]
    out = dict(W=W, blocks_after_entry=AFTER, Cm_seeds=len(cm), S20_sample=len(s20),
               Cm_by_m={m: sum(1 for t in cm if t[3] == m) for m in sorted({t[3] for t in cm})},
               failures=fails[:20], ok=not fails)
    (HERE / "adv_entry_final.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
