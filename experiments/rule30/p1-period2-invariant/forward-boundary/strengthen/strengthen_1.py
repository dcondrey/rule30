"""Item 1: margin census over three widths and two horizons, by the right_seed_margin instrument.
(WIDTH, M) = (16, 8192), (18, 4096), (20, 2048).  Longest zero run over all seeds and over
distinct traces per prefix M', longest tail run, and the fair-coin expectation of the maximum
over N distinct traces (exact law by faircoin.py, and log2(N M))."""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from right_seed_margin import PREFIXES, pack, reconstruct, right_traces, run_set, unpack  # noqa: E402
from faircoin import longest_run_cdf, max_law  # noqa: E402


def census(WIDTH, M):
    N, CH, K = 1 << WIDTH, 8192, (M + 1) // 2
    t0 = time.time()
    r_all = np.empty((M, N // 64), np.uint64)
    x_all = np.empty((M, N // 64), np.uint64)
    for c in range(N // CH):
        seeds = np.arange(c * CH, (c + 1) * CH)
        sbits = ((seeds[None, :] >> np.arange(WIDTH)[:, None]) & 1).astype(np.uint8)
        r = right_traces(pack(sbits), M)
        r_all[:, c * CH // 64:(c + 1) * CH // 64] = r
        x_all[:, c * CH // 64:(c + 1) * CH // 64] = reconstruct(r[0::2], M)
    print(f"  WIDTH={WIDTH} M={M}: traces and reconstruction {time.time() - t0:.1f}s", flush=True)
    rho_packed = np.empty((N, (K + 7) // 8), np.uint8)
    for c in range(N // CH):
        bits = unpack(r_all[0::2][:, c * CH // 64:(c + 1) * CH // 64], CH).T
        rho_packed[c * CH:(c + 1) * CH] = np.packbits(bits, axis=1)
    _, first = np.unique(rho_packed, axis=0, return_index=True)
    first = np.sort(first)
    del r_all, rho_packed
    stats = run_set(x_all, N, M)
    del x_all
    print(f"  WIDTH={WIDTH} M={M}: runs {time.time() - t0:.1f}s; distinct traces to k={K}: {len(first)}", flush=True)
    out = dict(WIDTH=WIDTH, M=M, N=N, K=K, distinct=int(len(first)), prefixes={})
    F = longest_run_cdf(M, 63)
    for Mp in [p for p in PREFIXES if p <= M]:
        v = stats["ZP"][Mp]
        vd = v[first]
        Fp = F if Mp == M else longest_run_cdf(Mp, 63)
        Gd, mean_d, mode_d = max_law(Fp, len(first))
        Ga, mean_a, mode_a = max_law(Fp, N)
        zd, za = int(vd.max()), int(v.max())
        out["prefixes"][Mp] = dict(max_all=za, max_distinct=zd, p99_distinct=float(np.percentile(vd, 99)),
                                   p90_distinct=float(np.percentile(vd, 90)), median_distinct=float(np.median(vd)),
                                   count_at_max_distinct=int((vd == zd).sum()),
                                   log2_NM_distinct=float(np.log2(len(first) * Mp)), log2_NM_all=float(np.log2(N * Mp)),
                                   fair_mean_max_distinct=mean_d, fair_mode_max_distinct=mode_d,
                                   p_max_ge_obs_distinct=float(1 - Gd[zd - 1]), p_max_le_obs_distinct=float(Gd[zd]),
                                   fair_mean_max_all=mean_a, p_max_ge_obs_all=float(1 - Ga[za - 1]))
        print(f"    M'={Mp:5d}: max Z all seeds {za} (fair-coin mean max over {N} = {mean_a:.2f}, P(max>={za}) = {1 - Ga[za - 1]:.3f}); "
              f"distinct {zd} x{int((vd == zd).sum())} (p99 {np.percentile(vd, 99):.1f}, p90 {np.percentile(vd, 90):.1f}, median {np.median(vd):.1f}; "
              f"fair-coin mean max over {len(first)} = {mean_d:.2f}, mode {mode_d}, P(max>={zd}) = {1 - Gd[zd - 1]:.3f}, "
              f"P(max<={zd}) = {Gd[zd]:.3f}; log2(NM) = {np.log2(len(first) * Mp):.2f})", flush=True)
    tail_all, tail_d = int(stats["TAIL"].max()), int(stats["TAIL"][first].max())
    growth = [out["prefixes"][b]["max_distinct"] - out["prefixes"][a]["max_distinct"] for a, b in zip(PREFIXES, PREFIXES[1:]) if b <= M]
    out.update(max_tail_all=tail_all, max_tail_distinct=tail_d, growth_per_doubling_distinct=growth,
               top=[(int(s), int(stats["Z"][s]), int(stats["A"][s]), int(stats["P"][s])) for s in first[np.argsort(-stats["Z"][first])[:10]]])
    print(f"    longest tail run: all seeds {tail_all}, distinct {tail_d}; growth of the distinct max per doubling from 256: {growth}; "
          f"top distinct (seed, Z, a, p): {out['top'][:5]}; {time.time() - t0:.1f}s", flush=True)
    return out


results = []
for WIDTH, M in [(16, 8192), (18, 4096), (20, 2048)]:
    results.append(census(WIDTH, M))
    json.dump(results, open(os.path.join(HERE, "strengthen_1.json"), "w"), indent=1)
print("summary (WIDTH, M): distinct N, max Z distinct / all, fair mean max over N, log2(NM), tail max, growth per doubling")
for r in results:
    p = r["prefixes"][r["M"]]
    print(f"  ({r['WIDTH']}, {r['M']}): N={r['distinct']}, max {p['max_distinct']} / {p['max_all']}, fair {p['fair_mean_max_distinct']:.2f}, "
          f"log2(NM) {p['log2_NM_distinct']:.2f}, tail {r['max_tail_all']}, growth {r['growth_per_doubling_distinct']}")
