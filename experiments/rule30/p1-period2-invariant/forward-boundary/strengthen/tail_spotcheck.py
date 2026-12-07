"""Are the period-5 and period-18 tails settled states?  The whole population, not a sample.

Pre-registered in ../../PREREGISTRATION-TAIL-SPOTCHECK.md.  Replaces the unlogged
twelve-and-six spot check quoted in the paper's "Does every trace settle?" section.

Test A: a strict settler of period 5 or 18 at k = 2048 is re-fitted at k = 8200.
Test B: its near-wall column j* is computed as shield_certificate.near_wall_pattern
        does, with max_pre = 2*pre + 2 as strengthen_4.py uses.

usage: tail_spotcheck.py [KEXT=8200]
run from P1:
  uv run --no-project --with numpy python forward-boundary/strengthen/tail_spotcheck.py
"""

import json
import os
import sys
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FB = os.path.dirname(HERE)
sys.path.insert(0, FB)
from right_seed_margin import hexseed, pack, right_traces, unpack  # noqa: E402
from shield_certificate import column_period, near_wall_pattern, spacetime  # noqa: E402

WIDTH, N, CH = 16, 1 << 16, 8192
TARGET_PERIODS = (5, 18)


def traces(kmax, seeds_wanted=None):
    """rho[s] = s(2k, 1) for k < kmax, and col1[s] = s(t, 1) for t < 2*kmax.

    seeds_wanted restricts what is kept; the recurrence still runs over every seed
    because right_traces is packed 64 seeds to a word.
    """
    M = 2 * kmax
    keep = None if seeds_wanted is None else np.asarray(sorted(seeds_wanted))
    rho = {} if keep is not None else None
    col1 = {} if keep is not None else None
    full = np.empty((M, N // 64), np.uint64) if keep is None else None
    for c in range(N // CH):
        lo, hi = c * CH, (c + 1) * CH
        sbits = ((np.arange(lo, hi)[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        r = right_traces(pack(sbits), M)
        if keep is None:
            full[:, lo // 64:hi // 64] = r
        else:
            here = keep[(keep >= lo) & (keep < hi)]
            if not len(here):
                continue
            bits = unpack(r, CH)
            for s in here:
                col = np.ascontiguousarray(bits[:, s - lo])
                col1[int(s)] = col
                rho[int(s)] = col[0::2]
    if keep is None:
        return unpack(full[0::2], N).T, None
    return rho, col1


def main():
    kext = int(sys.argv[1]) if len(sys.argv) > 1 else 8200
    t_start = time.time()

    rho2048, _ = traces(2048)
    strict = {}
    for s in range(N):
        ep = column_period(rho2048[s], 60, 10)
        if ep is not None:
            strict[s] = ep
    byp = Counter(p for p, _ in strict.values())
    print(f"strict settlers over all {N} seeds to k = 2048: {len(strict)}; by period {sorted(byp.items())} "
          f"({time.time() - t_start:.1f}s)", flush=True)
    for p in TARGET_PERIODS:
        print(f"  period {p}: {byp.get(p, 0)} seeds; preperiod range "
              f"{min((pre for q, pre in strict.values() if q == p), default=None)} to "
              f"{max((pre for q, pre in strict.values() if q == p), default=None)}", flush=True)

    pop = {s: ep for s, ep in strict.items() if ep[0] in TARGET_PERIODS}
    print(f"population: {len(pop)} seeds of periods {TARGET_PERIODS}; extending to k = {kext} "
          f"({time.time() - t_start:.1f}s)", flush=True)
    del rho2048

    rho_ext, col1 = traces(kext, pop)
    print(f"traces to k = {kext} computed ({time.time() - t_start:.1f}s)", flush=True)

    rows = []
    still, nearwall = [], []
    for s, (p, pre) in sorted(pop.items()):
        ep = column_period(rho_ext[s], 60, 10)
        max_pre = 2 * pre + 2
        cp1 = column_period(col1[s], 64, 10)
        jstar = 0
        if cp1 is not None and cp1[1] <= max_pre:
            # column 1 survives, so the full near-wall pattern is needed for this seed
            bits = np.array([(s >> j) & 1 for j in range(WIDTH)], np.uint8)
            nw = near_wall_pattern(spacetime(bits, 2 * kext, 40), max_pre)
            jstar = 0 if nw is None else nw[0]
        rows.append(dict(seed=hexseed(s, WIDTH), p=p, pre=pre, max_pre=max_pre,
                         still_periodic=None if ep is None else list(ep), jstar=jstar))
        if ep is not None:
            still.append(rows[-1])
        if jstar:
            nearwall.append(rows[-1])

    for p in TARGET_PERIODS:
        n_p = sum(1 for r in rows if r["p"] == p)
        s_p = sum(1 for r in still if r["p"] == p)
        j_p = sum(1 for r in nearwall if r["p"] == p)
        print(f"period {p}: {n_p} seeds; still periodic at k = {kext}: {s_p}; with a periodic near-wall column: {j_p}",
              flush=True)
    for r in still[:20]:
        print(f"  STILL PERIODIC seed {r['seed']} period {r['p']} -> {r['still_periodic']}", flush=True)
    for r in nearwall[:20]:
        print(f"  NEAR-WALL COLUMN seed {r['seed']} period {r['p']} jstar {r['jstar']}", flush=True)

    kill = bool(still or nearwall)
    print(f"KILL CONDITION FIRED: {kill}"
          f" ({len(still)} still periodic, {len(nearwall)} with a near-wall column)", flush=True)
    print(f"VERDICT: {'the paper claim is FALSE as written' if kill else 'the paper claim holds on the whole population'}",
          flush=True)
    json.dump(dict(kext=kext, population=len(pop), by_period={str(p): byp.get(p, 0) for p in TARGET_PERIODS},
                   still_periodic=still, near_wall=nearwall, rows=rows),
              open(HERE + "/tail_spotcheck.json", "w"), indent=1)
    print(f"total {time.time() - t_start:.1f}s", flush=True)
    return 1 if kill else 0


if __name__ == "__main__":
    sys.exit(main())
