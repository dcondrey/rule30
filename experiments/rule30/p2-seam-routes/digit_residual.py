"""T2 of PREREGISTRATION.md: the nonlinear residual of the digit coupling.

Over GF(2), c_(t+L) = c_t XOR x^t_(-L) XOR x^t_L XOR R_j(x^t) for L = 2^j,
because Rule 150 iterated 2^j times is x_(-L) + x_0 + x_L. Exact part: truth
tables of R_j on the window [-L, L]. Orbit part: lone-seed columns from
column_sim.c.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
JMAX = 10


def residual_table(L: int) -> np.ndarray:
    """R(x) for every window x_(-L..L); input bit i (LSB first) is cell i - L."""
    n = 2 * L + 1
    idx = np.arange(1 << n, dtype=np.int64)
    row = ((idx[:, None] >> np.arange(n)) & 1).astype(np.uint8)
    cur = row.copy()
    for _ in range(L):
        cur = cur[:, :-2] ^ (cur[:, 1:-1] | cur[:, 2:])
    fl = cur[:, 0]
    return fl ^ row[:, 0] ^ row[:, L] ^ row[:, 2 * L]


def exact_part() -> list[dict]:
    out = []
    for j in range(4):
        L = 1 << j
        R = residual_table(L)
        n = 2 * L + 1
        idx = np.arange(1 << n)
        infl = [float(np.mean(R != R[idx ^ (1 << i)])) for i in range(n)]
        out.append({"j": j, "L": L, "density": float(R.mean()),
                    "influence_by_cell": {str(i - L): round(v, 6) for i, v in enumerate(infl)},
                    "cells_with_zero_influence": [i - L for i, v in enumerate(infl) if v == 0]})
    return out


def orbit_part(path: pathlib.Path, kmin: int, kmax: int) -> dict:
    raw = np.fromfile(path, dtype=np.uint8).reshape(-1, 23)
    c = raw[:, 0]
    plus = {j: raw[:, 1 + 2 * j] for j in range(JMAX + 1)}
    minus = {j: raw[:, 2 + 2 * j] for j in range(JMAX + 1)}
    gate = bool(np.array_equal((c[1:] ^ c[:-1] ^ plus[0][:-1] ^ minus[0][:-1]), c[:-1] & plus[0][:-1]))
    if not gate:
        raise SystemExit("orientation gate failed: R_0 != c_t AND x_1")
    rows = []
    for k in range(kmin, kmax + 1):
        N = 1 << k
        t = np.arange(N, 2 * N)
        for j in range(JMAX + 1):
            L = 1 << j
            if 2 * N + L > c.size:
                raise SystemExit("simulation too short")
            defect = c[t] ^ c[t + L]
            lin = minus[j][t] ^ plus[j][t]
            res = defect ^ lin
            s = lambda b: int(np.sum(1 - 2 * b.astype(np.int64)))
            rows.append({"k": k, "j": j, "N": N, "defect_sum": s(defect), "linear_sum": s(lin),
                         "residual_sum": s(res), "residual_density": float(res.mean()),
                         "residual_over_sqrtN": s(res) / math.sqrt(N)})
    return {"gate_R0_equals_c_and_x1": gate, "rows": rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--columns", type=pathlib.Path, required=True)
    ap.add_argument("--kmin", type=int, default=14)
    ap.add_argument("--kmax", type=int, default=20)
    ap.add_argument("--out", type=pathlib.Path, default=HERE / "digit-residual.json")
    args = ap.parse_args()
    report = {"exact": exact_part(), "orbit": orbit_part(args.columns, args.kmin, args.kmax)}
    kill_orbit = all(abs(r["residual_over_sqrtN"]) <= 4 for r in report["orbit"]["rows"] if r["j"] >= 3)
    full_support = all(not e["cells_with_zero_influence"] or e["cells_with_zero_influence"] == [-e["L"]]
                       for e in report["exact"] if e["L"] in (4, 8))
    report["verdict"] = {"residual_region_is_whole_window_L4_L8": full_support,
                         "orbit_residual_balanced_j_ge_3": kill_orbit,
                         "kill_fires": full_support and kill_orbit}
    args.out.write_text(json.dumps(report, indent=1) + "\n")
    for e in report["exact"]:
        print(f"L={e['L']}: density {e['density']:.4f}, zero-influence cells {e['cells_with_zero_influence']}")
        print("   influence:", e["influence_by_cell"])
    print(" k  j   defect/sqrtN  linear/sqrtN  residual/sqrtN  res_density")
    for r in report["orbit"]["rows"]:
        sq = math.sqrt(r["N"])
        print(f"{r['k']:2d} {r['j']:2d} {r['defect_sum']/sq:12.2f} {r['linear_sum']/sq:13.2f} "
              f"{r['residual_over_sqrtN']:15.2f} {r['residual_density']:11.4f}")
    print("verdict:", json.dumps(report["verdict"]))


if __name__ == "__main__":
    main()
