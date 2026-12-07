#!/usr/bin/env python
"""Probe: is the dictated 4-state symbol e*_u eventually periodic at all, and with what period?
Also: max rho at n = 7..9 against the recorded wide D_n(c), and rho - tau - pi maximum."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_dt import build_endpoint, dictated_seq_vec, orbit_vec, rho_vec, sources_chunk, oracle_walk, wstr  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))
res = {}

# (1) e* eventual periodicity, any period <= 64, horizon 320 steps, all sources n = 8, 10, 12
for n in (8, 10, 12):
    syms = sources_chunk(n, 0, 1 << n)
    column, diagonal = build_endpoint(syms)
    S = 320
    for c in (2, 3):
        E, K = dictated_seq_vec(column, diagonal, c, S)
        tau, pi, _ = orbit_vec(diagonal, c, 3 * n + 16, want_states=False)
        N = 1 << n
        best = {}
        never = 0
        # for each source, the minimal period p <= 64 such that E[j] == E[j+p] for all j in [S-160, S-p)
        for i in range(N):
            found = None
            for p in range(1, 65):
                if np.all(E[i, S - 160:S - p] == E[i, S - 160 + p:S]):
                    found = p
                    break
            if found is None:
                never += 1
            else:
                best[found] = best.get(found, 0) + 1
        # e* restricted to the FIBRE-periodic regime: is the map (fibre) -> e* single valued on steps >= tau only?
        conflicts = 0
        for i in range(N):
            seen = {}
            t, p = int(tau[i]), int(pi[i])
            for j in range(t, S):
                k = int(K[i, j])
                if k in seen and seen[k] != int(E[i, j]):
                    conflicts += 1
                    break
                seen[k] = int(E[i, j])
        res[f"eperiod,{n},{c}"] = {"sources": N, "horizon": S, "tail_window": 160, "no_period_le_64": never,
                                   "period_hist": best, "sources_with_fibre_e_conflict_after_tau": conflicts}
        print(n, c, res[f"eperiod,{n},{c}"], flush=True)

# (2) one concrete word, printed: n = 10, c = 2, W = 1111111222 (record argmax, tau 20, pi 4)
W = tuple(int(x) for x in "1111111222")
tau, pi, es, rho = oracle_walk(W, 2, steps=80)
res["example"] = {"W": "1111111222", "c": 2, "tau": tau, "pi": pi, "rho": rho, "e_star_80": "".join(map(str, es))}
print(res["example"])

# (3) max rho at n = 7..9 vs recorded wide D (RESULTS-RW-LINEAR-SLACK.md section 3)
recorded = {7: (4, 4), 8: (3, 6), 9: (4, 8)}
d79 = {}
for n in (7, 8, 9):
    syms = sources_chunk(n, 0, 1 << n)
    column, diagonal = build_endpoint(syms)
    d79[n] = {"checker": tuple(int(rho_vec(column, diagonal, c, n + 4).max()) for c in (2, 3)), "recorded": recorded[n]}
    print(n, d79[n])
res["D_7_9"] = {str(k): v for k, v in d79.items()}

# (4) max of rho - tau - pi and of rho - tau over n = 10..16, both c (small, direct)
mx = {}
for n in range(10, 17):
    syms = sources_chunk(n, 0, 1 << n)
    column, diagonal = build_endpoint(syms)
    for c in (2, 3):
        tau, pi, _ = orbit_vec(diagonal, c, 3 * n + 16, want_states=False)
        rho = rho_vec(column, diagonal, c, n + 4)
        mx[f"{n},{c}"] = {"max_rho_minus_tau_minus_pi": int((rho - tau - pi).max()), "max_rho_minus_tau": int((rho - tau).max()),
                          "words_rho_ge_tau_plus_pi_minus_1": int((rho >= tau + pi - 1).sum())}
        print(n, c, mx[f"{n},{c}"])
res["rho_tau_pi_margin"] = mx
json.dump(res, open(os.path.join(OUT, "probe_estar.json"), "w"), indent=1)
