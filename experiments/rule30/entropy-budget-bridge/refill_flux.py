"""Paired-front refill on the actual singleton orbit versus P2 flux terms.

Pair (x^t, x^(t+p)), x^t = F^t(delta_0), Rule 30. Pre-registered primary lag
p = 2; lags 1 and 4 are diagnostics. Definitions are in SCOPE.md.

Outputs refill_flux_p{p}.json with:
  * validation of the flux identities (quarter-wave and black-path) at every t;
  * the indexing check eps_t = 0 whenever m_t = m_(t+1) = 0;
  * an exact integer left-kernel certificate y with y^T Phi = 0, y^T eps != 0
    (no constant-coefficient linear identity eps = Phi a exists);
  * out-of-sample least-squares residuals of R on cumulative flux features.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
LS = (0, 1, 2, 4, 8, 16, 32)


def pc(v):
    return v.bit_count()


def orbit_features(T, OFF):
    """Per-row features for rows s = 0..T-1 (plus rows kept for pairs)."""
    W = (1 << (2 * OFF + 1)) - 1
    right = W & ~((1 << OFF) - 1)  # positions i >= 0
    m = {k: 0 for k in range(4)}
    for i in range(0, OFF + 1):
        m[i % 4] |= 1 << (OFF + i)
    mL = {L: sum(1 << (OFF + i) for i in range(L + 1)) for L in LS}
    x = 1 << OFF
    prev = None
    rows = []
    feats = []
    for s in range(T):
        rows.append(x)
        c = (x >> OFF) & 1
        P = pc(x & m[1]) - pc(x & m[3])
        A = x & ((x >> 1) | (x >> 2))
        Bn = (x >> 1) & (x >> 2)
        K = 2 * (pc(A & m[0]) - pc(A & m[2])) + pc(Bn & m[0]) - pc(Bn & m[2])
        V = x & ~(x << 1) & W
        H = x & (x >> 1)
        if prev is None:
            Bm = Mm = 0
        else:
            y = prev
            ny = ~y & W
            Bm = (y << 1) & ny & (ny >> 1) & (ny >> 2) & W
            Mm = (ny << 1) & y & (ny >> 1) & (ny >> 2) & W
        f = {"c": c, "P": P, "K": K, "V0": (V >> OFF) & 1}
        for L in LS:
            f[f"R{L}"] = pc(V & mL[L])
            f[f"D{L}"] = pc(Bm & mL[L]) - pc(Mm & mL[L])
            f[f"H{L}"] = (H >> (OFF + L)) & 1
        f["R+"] = pc(V & right)
        f["D+"] = pc(Bm & right) - pc(Mm & right)
        feats.append(f)
        prev = x
        x = ((x << 1) ^ (x | (x >> 1))) & W
    return rows, feats


def validate(feats, T):
    bad = 0
    for s in range(1, T - 1):
        f, g, h = feats[s - 1], feats[s], feats[s + 1]
        if g["c"] != h["P"] - g["P"] + g["K"]:
            bad += 1
        for L in list(LS) + ["+"]:
            HL = g[f"H{L}"] if L != "+" else 0
            J2 = 2 * (g["V0"] + HL + g[f"D{L}"]) - 1
            if 2 * g["c"] - 1 != J2 - 2 * (g[f"R{L}"] - f[f"R{L}"]):
                bad += 1
    return bad


def pair_series(rows, p, OFF, T):
    low = (1 << OFF) - 1
    l, r, dl1, cen = [], [], [], []
    for t in range(T):
        d = rows[t] ^ rows[t + p]
        lo = d & low
        l.append(OFF - lo.bit_length() + 1)
        hi = d >> (OFF + 1)
        r.append((hi & -hi).bit_length() if hi else None)
        dl1.append((d >> (OFF + 1)) & 1)
        cen.append(((rows[t] >> OFF) & 1, (rows[t + p] >> OFF) & 1))
    return l, r, dl1, cen


def feature_names(p):
    per = ["c", "dP", "K", "J2_{L}", "dR_{L}"]
    names = []
    for k in (0, 1, p, p + 1):
        for L in list(LS) + ["+"]:
            for q in ("J2", "dR"):
                names.append(f"{q}{L}@{k}")
        for q in ("c", "dP", "K"):
            names.append(f"{q}@{k}")
    return names + ["const"]


def feature_row(feats, t, p):
    row = []
    for k in (0, 1, p, p + 1):
        s = t + k
        g, f, h = feats[s], feats[s - 1], feats[s + 1]
        for L in list(LS) + ["+"]:
            HL = g[f"H{L}"] if L != "+" else 0
            row.append(2 * (g["V0"] + HL + g[f"D{L}"]) - 1)
            row.append(g[f"R{L}"] - f[f"R{L}"])
        row.extend([g["c"], h["P"] - g["P"], g["K"]])
    row.append(1)
    return row


def left_kernel_witness(Phi, eps):
    """Exact rational y with y^T Phi = 0 and y^T eps != 0, or None."""
    n = len(Phi)
    m = len(Phi[0])
    # Solve over Q: row-reduce Phi^T augmented to find kernel of Phi^T (vectors y).
    A = [[Fraction(Phi[i][j]) for i in range(n)] for j in range(m)]
    piv_cols = []
    rr = 0
    for col in range(n):
        piv = next((i for i in range(rr, m) if A[i][col] != 0), None)
        if piv is None:
            continue
        A[rr], A[piv] = A[piv], A[rr]
        inv = 1 / A[rr][col]
        A[rr] = [v * inv for v in A[rr]]
        for i in range(m):
            if i != rr and A[i][col] != 0:
                fac = A[i][col]
                A[i] = [a - fac * b for a, b in zip(A[i], A[rr])]
        piv_cols.append(col)
        rr += 1
        if rr == m:
            break
    free = [c for c in range(n) if c not in set(piv_cols)]
    for fc in free:
        y = [Fraction(0)] * n
        y[fc] = Fraction(1)
        for i, pcl in enumerate(piv_cols):
            y[pcl] = -A[i][fc]
        if sum(a * b for a, b in zip(y, eps)) != 0:
            den = 1
            for v in y:
                den = math.lcm(den, v.denominator)
            yi = [int(v * den) for v in y]
            return yi, len(piv_cols)
    return None, len(piv_cols)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--p", type=int, default=2)
    ap.add_argument("--T", type=int, default=32000)
    ap.add_argument("--kernel-rows", type=int, default=260)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    p, T = args.p, args.T
    OFF = T + p + 8
    rows, feats = orbit_features(T + p + 3, OFF)
    bad = validate(feats, T + p + 2)
    assert bad == 0, bad
    l, r, dl1, cen = pair_series(rows, p, OFF, T + 1)
    m = [a ^ b for a, b in cen]
    g = [(1 - cen[t][0]) * dl1[t] for t in range(T + 1)]
    eps = [g[t] * l[t + 1] - (l[t + 1] - l[t] + 1) for t in range(T)]
    idx_viol = [t for t in range(T - 1) if m[t] == 0 and m[t + 1] == 0 and eps[t] != 0]
    R = [0]
    for t in range(T):
        R.append(R[-1] + eps[t])
    R = [R[t] - l[0] for t in range(T + 1)]  # R(t) = J(t) - t - l_t with J(0)=0
    # exact left-kernel certificates on two windows: early and late
    certs = []
    for start in (1, T // 2):
        tt = list(range(start, start + args.kernel_rows))
        Phi = [feature_row(feats, t, p) for t in tt]
        y, rank = left_kernel_witness(Phi, [eps[t] for t in tt])
        if y is not None:
            nz = [(tt[i], y[i]) for i in range(len(y)) if y[i]]
            certs.append({"window_start": start, "times_and_weights": nz, "rank_Phi": rank,
                          "n_features": len(Phi[0]),
                          "y_dot_eps": sum(y[i] * eps[tt[i]] for i in range(len(y)))})
        else:
            certs.append({"window_start": start, "times_and_weights": None, "rank_Phi": rank})
    cert = certs
    # identical-feature-row pairs with different eps
    seen = {}
    twin = None
    for t in range(1, T - p - 2):
        key = tuple(feature_row(feats, t, p))
        if key in seen and eps[seen[key]] != eps[t]:
            twin = [seen[key], t, eps[seen[key]], eps[t]]
            break
        seen.setdefault(key, t)
    # bounded-difference test: cumulative features, fit on first half
    X = np.array([feature_row(feats, t, p) for t in range(1, T - p - 2)], dtype=np.float64)
    ep = np.array(eps[1 : T - p - 2], dtype=np.float64)
    ls_rows = []
    for TT in sorted({min(x, T - p - 3) for x in (2000, 8000, T - p - 3)}):
        C = np.cumsum(X[:TT], axis=0)
        C = np.concatenate([C, np.ones((TT, 1))], axis=1)
        y_ = np.cumsum(ep[:TT])
        h = TT // 2
        coef, *_ = np.linalg.lstsq(C[:h], y_[:h], rcond=None)
        res = y_ - C @ coef
        B = np.stack([np.arange(1, TT + 1, dtype=np.float64), np.ones(TT)], axis=1)
        cb, *_ = np.linalg.lstsq(B[:h], y_[:h], rcond=None)
        rb = y_ - B @ cb
        ls_rows.append({
            "T": TT,
            "sup_res_train": float(np.max(np.abs(res[:h]))),
            "sup_res_test": float(np.max(np.abs(res[h:]))),
            "sup_R": float(np.max(np.abs(y_))),
            "baseline_drift_slope": float(cb[0]),
            "baseline_sup_res_test": float(np.max(np.abs(rb[h:]))),
            "max_l_to_T": int(max(l[: TT + 1])),
        })
    # summary statistics of the refill
    n_ev = sum(1 for t in range(T) if eps[t] != 0)
    out = {
        "date": "2026-09-29",
        "lag": p,
        "T": T,
        "gating_centre": "x^t_0 (first copy)",
        "flux_identity_violations": bad,
        "indexing_check_violations": len(idx_viol),
        "centre_mismatch_density": sum(m[:T]) / T,
        "nonzero_eps_count": n_ev,
        "R_final": R[T],
        "R_min": min(R),
        "R_max": max(R),
        "l_max": max(l[: T + 1]),
        "l_prefix": l[:40],
        "eps_prefix": eps[:40],
        "left_kernel_certificate": cert,
        "twin_feature_rows": twin,
        "least_squares": ls_rows,
        "feature_names": feature_names(p),
        "script_sha256": sha(__file__),
    }
    path = Path(args.out or HERE / f"refill_flux_p{p}.json")
    path.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: out[k] for k in out if k not in ("feature_names", "left_kernel_certificate")}, indent=1)[:3000])
    for c in cert:
        print("certificate:", {k: c[k] for k in c if k != "times_and_weights"}, None if c["times_and_weights"] is None else len(c["times_and_weights"]))


if __name__ == "__main__":
    main()
