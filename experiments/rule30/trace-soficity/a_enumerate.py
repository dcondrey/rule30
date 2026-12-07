"""(A) Width-1 and width-2 trace languages of Rule 30: counts, growth, validation.

Usage: uv run --offline --no-project --with numpy python a_enumerate.py [NMAX] [NPZ_CACHE]
Writes trace-languages.json. NMAX defaults to 22. If NPZ_CACHE is given the key arrays
L2(n) are saved there (outside the repo) for the other scripts.
"""
import json
import math
import sys

import numpy as np

import trace_lang as tl

CATALOG_R = [2, 3, 5, 8, 12, 17, 25, 36, 50, 68, 91, 119, 156, 199, 251, 316, 393, 487,
             596, 721, 875, 1054, 1255, 1493, 1780, 2111, 2483, 2904, 3378, 3908]  # |R_m|, m=1..30

nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 22
cache = sys.argv[2] if len(sys.argv) > 2 else None

L = tl.l2_all(nmax, verbose=True)

out = {"date": "2026-10-04", "nmax": nmax, "validation": {}, "p1": {}, "p2": {}, "ratio_p2": {},
       "log2_ratio_p2": {}, "R_fibre": {}}

# brute-force validation n <= 8
bf_ok = True
for n in range(1, 9):
    bf = tl.l2_bruteforce(n)
    ok = bool(np.array_equal(L[n], bf))
    bf_ok &= ok
    out["validation"][f"bruteforce_n{n}"] = {"recursion": int(len(L[n])), "bruteforce": int(len(bf)), "equal": ok}
out["validation"]["bruteforce_all_equal_n_le_8"] = bf_ok

# width 1: projections
w1_ok = True
for n in range(1, nmax + 1):
    a, b = tl.unpack(L[n])
    na, nb = len(np.unique(a)), len(np.unique(b))
    out["p1"][n] = na
    w1_ok &= (na == 2 ** n == nb)
out["validation"]["width1_full_shift_all_n"] = bool(w1_ok)

# width 2 counts
prev = None
for n in range(1, nmax + 1):
    c = int(len(L[n]))
    out["p2"][n] = c
    if prev:
        out["ratio_p2"][n] = c / prev
        out["log2_ratio_p2"][n] = math.log2(c / prev)
    prev = c
out["p2_nth_root_last"] = out["p2"][nmax] ** (1 / nmax)
last5 = [out["ratio_p2"][n] for n in range(nmax - 4, nmax + 1)]
out["ratio_p2_last5"] = last5
out["nks_2_25_consistent_last5"] = all(2.20 <= r <= 2.30 for r in last5)
out["fraction_of_4n"] = {n: out["p2"][n] / 4 ** n for n in sorted({8, 12, 16, nmax} & set(out["p2"]))}

# driven fibre: column 0 = t mod 2, column 1 decimated to even times, height 2m-1
r_ok = True
for n in range(1, nmax + 1, 2):
    m = (n + 1) // 2
    cnt = tl.drive_fibre_even(L[n], n)
    cat = CATALOG_R[m - 1]
    out["R_fibre"][m] = {"computed": int(cnt), "catalog": cat, "equal": cnt == cat}
    r_ok &= (cnt == cat)
out["validation"]["R_fibre_matches_catalog"] = bool(r_ok)

if cache:
    np.savez(cache, **{f"L{n}": L[n] for n in range(1, nmax + 1)})

json.dump(out, open("trace-languages.json", "w"), indent=1)
print(json.dumps({k: out[k] for k in ("validation", "p2", "ratio_p2_last5", "nks_2_25_consistent_last5", "p2_nth_root_last")}, indent=1))
