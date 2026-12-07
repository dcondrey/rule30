"""Test the cluster claim of attempt-counterexample-hunt.md step 5 / counterexample-hunt_neff.py:
"seeds sharing a forced rho tail of length j keep or lose the next (L1) condition together".

Exhaustive width-w census by rho prefixes (hunt_s3 machinery).  Survivors at level j (K >= cw + j)
are grouped by their tail rho_cw..rho_(cw+j-1); a cluster "splits" when it holds both a seed that
keeps condition cw+j (K >= cw+j+1) and one that loses it (K == cw+j).  Also counts the finer
clusters keyed by the tail of length j+1 (which fixes cell -(2j+1) too).

usage: refute_counterexample-hunt_cluster.py w [w ...]
"""
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import hunt_s3 as H  # noqa: E402


def census(w):
    Kp = (w + 1) // 2
    Tmax = w + 2 * H.FCAP + 2
    kcap = (Tmax + 1) // 2
    enum_bits = Kp - 1 if w % 2 == 1 else Kp
    total = 1 << enum_bits
    allK, allev, allseeds = [], [], []
    for start in range(0, total, H.CH):
        count = min(H.CH, total - start)
        rho = H.rho_prefixes(start, count, enum_bits)
        if w % 2 == 1:
            rho = np.concatenate([rho, np.zeros((count, 1), np.uint8)], axis=1)
        seeds, rho = H.width_seeds_from_rho(rho, w)
        if len(seeds) == 0:
            continue
        res = H.simulate(seeds, Tmax, ret_even=kcap)
        allK.append(res["K"])
        allev.append(res["even"].T.copy())
        allseeds.append(seeds)
    return np.concatenate(allK), np.concatenate(allev), np.concatenate(allseeds), kcap


def main():
    for w in map(int, sys.argv[1:]):
        K, ev, seeds, kcap = census(w)
        cw = (w + 1) // 2
        assert K.max() < kcap
        surv = K >= cw
        K, ev, seeds = K[surv], ev[surv], seeds[surv]
        rho = 1 - ev
        print(f"w={w} N_w={len(K)} max K={K.max()} free={K.max() - cw}")
        print("  j | n_j | clusters D_j (tail len j) | split | mixed-seeds | clusters (tail len j+1) | split | example split pair (tail len j+1)")
        jmax = int(K.max()) - cw
        for j in range(max(0, jmax - 16), jmax + 1):
            lv = K >= cw + j
            idx = np.flatnonzero(lv)
            keep = K[idx] >= cw + j + 1
            groups = defaultdict(list)
            groups1 = defaultdict(list)
            for i, kp in zip(idx, keep):
                groups[rho[i, cw:cw + j].tobytes()].append(bool(kp))
                groups1[rho[i, cw:cw + j + 1].tobytes()].append((bool(kp), int(i)))
            split = sum(1 for g in groups.values() if any(g) and not all(g))
            mixed = sum(len(g) for g in groups.values() if any(g) and not all(g))
            split1 = [g for g in groups1.values() if any(k for k, _ in g) and not all(k for k, _ in g)]
            ex = ""
            if split1 and j >= max(0, jmax - 6):
                g = split1[0]
                a = next(i for k, i in g if k)
                b = next(i for k, i in g if not k)
                ex = f"keep {H.seed_str(seeds[a])} K={K[a]} / lose {H.seed_str(seeds[b])} K={K[b]}"
            print(f"  {j:2d} | {len(idx):8d} | {len(groups):7d} | {split:6d} | {mixed:8d} | {len(groups1):7d} | {len(split1):6d} | {ex}")


if __name__ == "__main__":
    main()
