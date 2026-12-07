"""Shield traps: from the certified seeds of shield_certificate.py, build closed sets of near-wall
states (traps), verify closure directly, and sweep every width-16 seed for entry into a trap at
ANY time t <= T.

A trap is a set S of pairs (t mod L, columns 1..J) such that for every state in S and every
value of column J+1 the driven Rule 30 step (pin as column 0) lands in S, and every state in S
has columns 1..j* equal to one fixed L-periodic pattern at its phase.  Closure is re-checked
here on the merged sets, independently of the per-seed search that produced them.  If a finite
configuration (W, 0, y) had a period-two centre column, its right half-line would be the driven
one forever; if that half-line's state at some time is in a trap, the trace rho(y) is periodic
from then on and the eventually-periodic lemma (RESULTS-RIGHT-SEED-MARGIN.md section 7) gives a
contradiction.  So every right seed whose driven evolution enters a trap satisfies (PT2)
exactly, whatever its width and whatever the left row.

usage: shield_traps.py [T=4096] [Jmax=28]
"""
import json
import sys
import time
from collections import Counter, defaultdict

import numpy as np

HERE = __file__.rsplit("/", 1)[0] if "/" in __file__ else "."
sys.path.insert(0, HERE)
from right_seed_margin import pack, hexseed  # noqa: E402
from shield_certificate import spacetime, near_wall_pattern  # noqa: E402

ONES = np.uint64(0xFFFFFFFFFFFFFFFF)
ZERO = np.uint64(0)


def reach(st, jstar, L, t0, pattern, J, cap=3_000_000):
    """Reachable (phase, cols) set under adversarial column J+1; None if the pattern is violated."""
    mask = (1 << J) - 1
    mstar = (1 << jstar) - 1
    start = 0
    for j in range(1, J + 1):
        start |= int(st[t0, j - 1]) << (j - 1)
    seen = {(t0 % L, start)}
    stack = [(t0 % L, start)]
    while stack:
        ph, cols = stack.pop()
        if (cols & mstar) != pattern[ph]:
            return None
        left = ((cols << 1) | (ph & 1)) & mask
        for b in (0, 1):
            new = (left ^ (cols | ((cols >> 1) | (b << (J - 1))))) & mask
            s = ((ph + 1) % L, new)
            if s not in seen:
                seen.add(s)
                stack.append(s)
                if len(seen) > cap:
                    return None
    return seen


def closed(S, L, J):
    mask = (1 << J) - 1
    for ph, cols in S:
        left = ((cols << 1) | (ph & 1)) & mask
        for b in (0, 1):
            new = (left ^ (cols | ((cols >> 1) | (b << (J - 1))))) & mask
            if ((ph + 1) % L, new) not in S:
                return False
    return True


def main():
    T = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
    Jmax = int(sys.argv[2]) if len(sys.argv) > 2 else 28
    WIDTH, N, CH = 16, 1 << 16, 8192
    t0 = time.time()
    cert = json.load(open(HERE + "/shield_certificate_pre0.json"))
    proved = [r for r in cert if r.get("verdict") == "PROVED"]
    traps = defaultdict(set)  # (L, J) -> set of (phase, cols)
    meta = {}
    for r in proved:
        s = int(r["seed"], 16)
        bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
        st = spacetime(bits, 4200, 40)
        nw = near_wall_pattern(st, max_pre=2)
        jstar, L, tt0, pattern = nw
        S = reach(st, jstar, L, tt0, pattern, r["J"])
        assert S is not None, r
        traps[(L, r["J"])] |= S
        meta.setdefault((L, r["J"]), Counter())[(jstar, tuple(pattern))] += 1
    print(f"traps from {len(proved)} certified seeds, grouped by (L, J): "
          + ", ".join(f"({L},{J}): {len(S)} states from {sum(meta[(L, J)].values())} seeds, {len(meta[(L, J)])} patterns"
                      for (L, J), S in sorted(traps.items())))
    for (L, J), S in sorted(traps.items()):
        ok = closed(S, L, J)
        print(f"  closure check (L={L}, J={J}, {len(S)} states, every state, both inputs): {'PASS' if ok else 'FAIL'}")
        assert ok
    # pattern consistency inside each merged trap is inherited from the per-seed checks; a merged
    # trap may hold several patterns (different j*), each state carrying its own.
    groups = []
    for (L, J), S in sorted(traps.items()):
        keys = np.array(sorted((ph << J) | cols for ph, cols in S), dtype=np.int64)
        groups.append((L, J, keys))
    print(f"traps built and verified: {time.time() - t0:.1f}s")

    # sweep: driven right half-line of every seed, columns 1..Jmax at every t
    first_entry = np.full(N, -1, np.int64)
    entry_group = np.full(N, -1, np.int64)
    weights = (np.int64(1) << np.arange(Jmax, dtype=np.int64))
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
            state = (cols.astype(np.int64).T * weights).sum(axis=1)  # (CH,)
            for gi, (L, J, keys) in enumerate(groups):
                k = ((t % L) << J) | (state & ((1 << J) - 1))
                hit = np.isin(k, keys) & (fe < 0)
                fe[hit] = t
                eg[hit] = gi
            n = WIDTH + t + 1
            left[0] = ONES if (t & 1) else ZERO
            left[1:n] = row[:n - 1]
            row[:n] = left[:n] ^ (row[:n] | row[1:n + 1])
        print(f"  chunk {c}: {time.time() - t0:.1f}s, entered so far {(first_entry >= 0).sum()}")
    entered = first_entry >= 0
    cert_seeds = np.array([int(r["seed"], 16) for r in proved])
    print(f"\nseeds whose driven evolution enters a trap by t <= {T}: {int(entered.sum())} of {N}")
    print(f"  all {len(proved)} certified seeds enter (at their t0): {bool(entered[cert_seeds].all())}; "
          f"entry times of certified seeds: {sorted(Counter(first_entry[cert_seeds].tolist()).items())}")
    late = entered & ~np.isin(np.arange(N), cert_seeds)
    print(f"  seeds not in the certified list that enter a trap: {int(late.sum())}")
    fe_l = first_entry[late]
    if late.any():
        print(f"  their entry times: min {fe_l.min()}, median {int(np.median(fe_l))}, max {fe_l.max()}; "
              f"histogram (log2 bins): {np.histogram(fe_l, bins=[0, 1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096])[0].tolist()}")
        print(f"  by trap group: {sorted(Counter(entry_group[late].tolist()).items())}  (groups: {[(L, J) for L, J, _ in groups]})")
        ex = np.flatnonzero(late)[np.argsort(-first_entry[late])][:8]
        print("  latest entries: " + ", ".join(f"{hexseed(int(s), WIDTH)}@{int(first_entry[s])}" for s in ex))
    print(f"\n(PT2) holds exactly for {int(entered.sum())} of the {N} width-16 right seeds (trap entry + eventually-periodic lemma); "
          f"{int((~entered).sum())} undecided.")
    json.dump(dict(T=T, Jmax=Jmax, groups=[(L, J, len(k)) for L, J, k in groups],
                   entered=int(entered.sum()), first_entry=first_entry.tolist()),
              open(HERE + "/shield_traps.json", "w"))
    print(f"done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
