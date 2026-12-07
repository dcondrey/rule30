"""Item 3: the eleven-trap sweep of shield_traps.py to T = 16384 over all 2^16 width-16 seeds.
Traps are rebuilt exactly as shield_traps.main does (reach from each PROVED seed of
shield_certificate_pre0.json, merged by (L, J), closure re-verified); the membership test is
np.searchsorted on the sorted key arrays instead of np.isin, and the row update is confined to
the light cone of columns 1..Jmax at time T.  Gate: first entries at t <= 4096 must equal
shield_traps.json.

usage: strengthen_3.py [T=16384] [Jmax=28]
"""
import json
import os
import sys
import time
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.dirname(HERE)
sys.path.insert(0, FB)
from right_seed_margin import pack, hexseed  # noqa: E402
from shield_certificate import spacetime, near_wall_pattern  # noqa: E402
from shield_traps import reach, closed  # noqa: E402

ONES = np.uint64(0xFFFFFFFFFFFFFFFF)
ZERO = np.uint64(0)


def member(keys, k):
    i = np.searchsorted(keys, k)
    i[i == len(keys)] = 0
    return keys[i] == k


def main():
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 16384
    Jmax = int(sys.argv[2]) if len(sys.argv) > 2 else 28
    WIDTH, N, CH = 16, 1 << 16, 8192
    t0 = time.time()
    cert = json.load(open(FB + "/shield_certificate_pre0.json"))
    proved = [r for r in cert if r.get("verdict") == "PROVED"]
    traps = defaultdict(set)
    for r in proved:
        s = int(r["seed"], 16)
        bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
        st = spacetime(bits, 4200, 40)
        jstar, L, tt0, pattern = near_wall_pattern(st, max_pre=2)
        S = reach(st, jstar, L, tt0, pattern, r["J"])
        assert S is not None, r
        traps[(L, r["J"])] |= S
    groups = []
    for (L, J), S in sorted(traps.items()):
        assert closed(S, L, J)
        keys = np.array(sorted((ph << J) | cols for ph, cols in S), dtype=np.int64)
        groups.append((L, J, keys))
    old = json.load(open(FB + "/shield_traps.json"))
    assert [(L, J, len(k)) for L, J, k in groups] == [tuple(g) for g in old["groups"]], "trap groups differ from shield_traps.json"
    print(f"traps rebuilt and re-verified closed, {len(groups)} groups {[(L, J, len(k)) for L, J, k in groups]}: {time.time() - t0:.1f}s", flush=True)

    first_entry = np.full(N, -1, np.int64)
    entry_group = np.full(N, -1, np.int64)
    weights = (np.int64(1) << np.arange(Jmax, dtype=np.int64))
    masks = [(L, J, keys, np.int64((1 << J) - 1)) for L, J, keys in groups]
    for c in range(N // CH):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        seed_words = pack(sbits)
        NW = seed_words.shape[1]
        Wc = WIDTH + T + 2
        row = np.zeros((Wc, NW), np.uint64)
        row[:WIDTH] = seed_words
        left = np.empty((Wc, NW), np.uint64)
        fe = first_entry[c * CH:(c + 1) * CH]
        eg = entry_group[c * CH:(c + 1) * CH]
        for t in range(T):
            cols = np.unpackbits(np.ascontiguousarray(row[:Jmax]).view(np.uint8), axis=1, bitorder="little")[:, :CH]
            state = (cols.astype(np.int64).T * weights).sum(axis=1)
            for gi, (L, J, keys, mask) in enumerate(masks):
                k = (np.int64(t % L) << J) | (state & mask)
                hit = member(keys, k) & (fe < 0)
                fe[hit] = t
                eg[hit] = gi
            # cells beyond WIDTH + t are zero; cells beyond Jmax + T - 1 - t never reach columns <= Jmax by T - 1
            n = min(WIDTH + t + 1, Jmax + T - 1 - t)
            left[0] = ONES if (t & 1) else ZERO
            left[1:n] = row[:n - 1]
            row[:n] = left[:n] ^ (row[:n] | row[1:n + 1])
        print(f"  chunk {c}: {time.time() - t0:.1f}s, entered so far {(first_entry >= 0).sum()}", flush=True)
    old_fe = np.array(old["first_entry"])
    gate = bool(np.array_equal(np.where(first_entry <= old["T"] - 1, first_entry, -1), old_fe))
    print(f"gate: entries at t < {old['T']} equal shield_traps.json: {'PASS' if gate else 'FAIL'}")
    entered = first_entry >= 0
    cert_seeds = np.array([int(r["seed"], 16) for r in proved])
    late = entered & ~np.isin(np.arange(N), cert_seeds)
    fe_l = first_entry[late]
    print(f"seeds whose driven evolution enters a trap by t < {T}: {int(entered.sum())} of {N}; "
          f"not in the certified list: {int(late.sum())}, entry times min {fe_l.min()}, median {int(np.median(fe_l))}, max {fe_l.max()}")
    bins = [0] + [1 << i for i in range(15)]
    print(f"  histogram of entry times over {bins}: {np.histogram(fe_l, bins=bins)[0].tolist()}")
    print(f"  entries with t >= 4096: {int((first_entry >= 4096).sum())}; entries with t >= 148: {int((first_entry >= 148).sum())}")
    print(f"  by trap group: {sorted(Counter(entry_group[late].tolist()).items())}")
    ex = np.flatnonzero(late)[np.argsort(-first_entry[late])][:8]
    print("  latest entries: " + ", ".join(f"{hexseed(int(s), WIDTH)}@{int(first_entry[s])}" for s in ex))
    json.dump(dict(T=T, Jmax=Jmax, groups=[(L, J, len(k)) for L, J, k in groups], gate=gate,
                   entered=int(entered.sum()), first_entry=first_entry.tolist()),
              open(HERE + "/strengthen_3.json", "w"))
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
