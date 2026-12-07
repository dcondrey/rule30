"""Reads the orbit_rule*.npz series written by orbit_events.py and writes analysis.json.

Checks and measurements (all exact integer arithmetic on the stored counts):
  telescoping      A(T) = P_T + sum_(t<T) K_t            (quarter wave; sixth wave for g10 = 0)
  event split      sum K_t = 2 (sum G0 - sum G2) - c (sum N1 - sum N3)   and, for Rule 30, the 11/101 form
  column balance   for every window column j: count of x_j over [1,T] equals
                   count(x_(j-1)) + count(x_j) + count(x_(j+1)) - 2 count(G_(j-1)) + c count(N_j)  up to |.| <= 1
  cutoff current   sum_(t<T) K_L^t = count(x_0) - count(x_L) + P_L(x^T) - P_L(x^0),  |P_L| <= L/2, for L = 4..124
  11 profile       time density of 11 at (j, j+1) per dyadic block, and its stability at the centre pair
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RULES = {30: (1, 1), 150: (1, 0), 90: (0, 1), 210: (0, 0)}


def analyze(path):
    d = np.load(path)
    rule = int(d["rule"]); T = int(d["T"]); W = int(d["W"])
    g10, g11 = RULES[rule]
    c = g11 - g10 - 1
    per = 4 if g10 else 6
    S = {k: d[k].astype(np.int64) for k in ("x0", "P", "K", "P6", "K6", "N0", "N1", "N2", "N3", "G0", "G2", "H0", "H2")}
    col = {k: d["col_" + k] for k in ("x", "N", "G", "H")}          # (blocks, 2W): site j at column j + W
    tot = {k: v.sum(axis=0) for k, v in col.items()}
    A = int(S["x0"].sum())
    out = {"rule": rule, "T": T, "W": W, "A": A, "density_centre": A / T}
    sums = {k: int(v.sum()) for k, v in S.items()}
    out["sums"] = sums
    out["averages"] = {k: v / T for k, v in sums.items()}
    # telescoping needs P_T, which is P at the row after the last stored step: recover it from the identity
    # x_0^t = P_(t+1) - P_t + K_t  =>  P_T = x_0^(T-1) - K_(T-1) + P_(T-1)
    P_T = int(S["x0"][-1] - S["K"][-1] + S["P"][-1]) if g10 else None
    out["P_T"] = P_T
    if g10:
        out["stepwise_identity_ok"] = bool(np.all(S["x0"][:-1] == S["P"][1:] - S["P"][:-1] + S["K"][:-1]))
        out["telescoped_ok"] = bool(A == P_T + sums["K"])
        out["sumK_minus_half_T"] = sums["K"] - T // 2
        out["max_abs_P"] = int(np.abs(S["P"]).max())
    else:
        out["quarter_form_ok"] = bool(np.all(S["x0"][:-1] == S["P"][1:] + S["K"][:-1]))
        out["stepwise_identity6_ok"] = bool(np.all(S["x0"][:-1] == S["P6"][1:] - S["P6"][:-1] + S["K6"][:-1]))
        out["max_abs_P6"] = int(np.abs(S["P6"]).max())
        out["K_all_zero"] = bool(np.all(S["K"] == 0))
    out["event_split_ok"] = bool(sums["K"] == 2 * (sums["G0"] - sums["G2"]) - c * (sums["N1"] - sums["N3"]))
    if rule == 30:
        out["event_split_11_101_ok"] = bool(sums["K"] == 2 * (sums["N0"] + sums["H0"]) + sums["N1"] - 2 * (sums["N2"] + sums["H2"]) - sums["N3"])
        out["G_is_N_plus_H"] = bool(np.all(S["G0"] == S["N0"] + S["H0"]) and np.all(S["G2"] == S["N2"] + S["H2"]))
    # column balance over the window (j from -W+2 to W-3 so every neighbour is inside)
    bal_viol = []
    for j in range(-W + 2, W - 3):
        i = j + W
        lhs = tot["x"][i]                          # count over t in [0, T)
        rhs = tot["x"][i - 1] + g10 * tot["x"][i] + tot["x"][i + 1] - 2 * tot["G"][i - 1] + c * tot["N"][i]   # count over t in [1, T]
        if abs(int(lhs - rhs)) > 1:
            bal_viol.append(j)
    out["column_balance_violations"] = bal_viol
    # cutoff currents
    v = [0, 1, 0, -1] if g10 else [0, 1, 1, 0, -1, -1]
    cut = {}
    for L in range(per, W - 2, per):
        sK = 0
        for j in range(L):
            sK += v[(j + 1) % per] * (2 * int(tot["G"][j + W]) - c * int(tot["N"][j + 1 + W]))
        diff = int(sK - (int(tot["x"][W]) - int(tot["x"][L + W])))
        cut[L] = {"sum_K_L": sK, "count0_minus_countL": int(tot["x"][W]) - int(tot["x"][L + W]), "residual": diff,
                  "residual_within_L_over_2": bool(abs(diff) <= L // 2)}
    out["cutoff"] = cut
    # densities over the whole run by column
    D = tot["x"] / T
    E = tot["N"] / T
    Gd = tot["G"] / T
    Hd = tot["H"] / T
    js = list(range(-16, 17))
    out["profile_all_time"] = {"j": js, "D": [float(D[j + W]) for j in js], "E11": [float(E[j + W]) for j in js],
                               "G": [float(Gd[j + W]) for j in js], "H101": [float(Hd[j + W]) for j in js]}
    # 11 density at the centre pair and at |j| <= 128 per dyadic block
    nblk = col["N"].shape[0]
    blocks = {}
    for k in range(nblk):
        lo = 0 if k == 0 else 1 << (k - 1)
        hi = 1 if k == 0 else 1 << k
        n = hi - lo
        if n < 1024:
            continue
        row = col["N"][k] / n
        blocks[str(k - 1)] = {"t_range": [lo, hi], "E11_centre": float(row[W]), "E11_min_|j|<=64": float(row[W - 64:W + 65].min()),
                              "E11_max_|j|<=64": float(row[W - 64:W + 65].max()), "E11_mean_|j|<=64": float(row[W - 64:W + 65].mean()),
                              "D_centre": float(col["x"][k][W] / n), "H101_centre": float(col["H"][k][W] / n)}
    out["blocks"] = blocks
    ks = sorted(int(k) for k in blocks)
    if ks:
        ref = blocks[str(ks[-1])]["E11_centre"]
        stab = {str(k): {"dev": blocks[str(k)]["E11_centre"] - ref, "tol": 3 / np.sqrt(2 ** k),
                         "within": bool(abs(blocks[str(k)]["E11_centre"] - ref) <= 3 / np.sqrt(2 ** k))} for k in ks if k >= 10}
        out["centre_11_stability_vs_last_block"] = stab
        vals = [blocks[str(k)]["E11_centre"] for k in ks if k >= 10]
        out["centre_11_monotone_decay"] = bool(all(b < a for a, b in zip(vals, vals[1:])) and (vals[-1] < vals[0] / 2)) if len(vals) > 1 else None
    return out


if __name__ == "__main__":
    files = sorted(HERE.glob("orbit_rule*_T*.npz")) if len(sys.argv) < 2 else [Path(p) for p in sys.argv[1:]]
    res = {str(p.name): analyze(p) for p in files}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    for name, r in res.items():
        keys = [k for k in r if k not in ("cutoff", "profile_all_time", "blocks", "centre_11_stability_vs_last_block")]
        print(name, json.dumps({k: r[k] for k in keys}))
        print("  centre 11 by block:", {k: round(v["E11_centre"], 4) for k, v in r["blocks"].items()})
        print("  cutoff residuals:", {L: c["residual"] for L, c in r["cutoff"].items()})
