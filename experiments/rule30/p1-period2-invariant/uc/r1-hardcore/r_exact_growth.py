#!/usr/bin/env python3
"""Growth of the exact actual-right language |R_m|: is it subexponential?

Reads the counts of an r_exact_sat.py record and prints, per length m, the
ratio |R_m| / |R_(m-1)|, the local entropy h_m = log2(ratio) in bits, and the
local polynomial exponent a_m = m ln(ratio); then fits four models to ln|R_m|
on the window m >= --min-m and reports their residuals, the entropy each
implies, and their predictions beyond the record, so that a longer run can
test them.

    EXP      ln N = c + h m                    entropy h / ln 2 bits per symbol
    POLY     ln N = c + a ln m                 zero entropy
    POLYEXP  ln N = c + a ln m + h m           entropy h / ln 2 bits per symbol
    STRETCH  ln N = c + k m^beta               zero entropy for beta < 1

Under POLYEXP the local exponent a_m is linear in m with slope h; under
STRETCH ln a_m is linear in ln m with slope beta; under POLY a_m is constant.
The counts are exact, so the models are separated only where their
predictions differ by more than the fit residual; the script says where.

    uv run --no-project --with numpy python r_exact_growth.py r_exact_language_m48.json --min-m 20
"""

from __future__ import annotations

import argparse
import json
import math

import numpy as np


def fit_linear(design: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    coef, *_ = np.linalg.lstsq(design, y, rcond=None)
    rms = float(np.sqrt(np.mean((design @ coef - y) ** 2)))
    return coef, rms


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("record")
    ap.add_argument("--min-m", type=int, default=20)
    ap.add_argument("--max-m", type=int, default=0, help="end of the fit window (default: the record's end); later lengths are out-of-sample")
    ap.add_argument("--predict", type=int, default=16, help="lengths past the window to predict")
    args = ap.parse_args()
    with open(args.record) as fh:
        counts = json.load(fh)["counts"]
    M = len(counts)
    top = args.max_m or M
    m = np.arange(1, M + 1, dtype=float)
    N = np.array(counts, dtype=float)
    lnN = np.log(N)

    print(f"record: |R_m| through m = {M}")
    print("  m     |R_m|   ratio   h_m(bits)   a_m = m ln(ratio)")
    for i in range(1, M):
        ratio = N[i] / N[i - 1]
        print(f"{i + 1:3d} {int(N[i]):9d}  {ratio:6.4f}   {math.log2(ratio):7.4f}   {(i + 1) * math.log(ratio):7.3f}")

    w = (m >= args.min_m) & (m <= top)
    mw, yw = m[w], lnN[w]
    ones = np.ones_like(mw)
    fits = {}
    exp_coef, exp_rms = fit_linear(np.column_stack([ones, mw]), yw)
    fits["EXP"] = (exp_rms, exp_coef, lambda x, c=exp_coef: c[0] + c[1] * x, exp_coef[1] / math.log(2))
    poly_coef, poly_rms = fit_linear(np.column_stack([ones, np.log(mw)]), yw)
    fits["POLY"] = (poly_rms, poly_coef, lambda x, c=poly_coef: c[0] + c[1] * np.log(x), 0.0)
    pe_coef, pe_rms = fit_linear(np.column_stack([ones, np.log(mw), mw]), yw)
    fits["POLYEXP"] = (pe_rms, pe_coef, lambda x, c=pe_coef: c[0] + c[1] * np.log(x) + c[2] * x, pe_coef[2] / math.log(2))
    best = None
    for beta in np.arange(0.05, 1.0001, 0.005):
        c_beta, r_beta = fit_linear(np.column_stack([ones, mw**beta]), yw)
        if best is None or r_beta < best[0]:
            best = (r_beta, c_beta, float(beta))
    st_rms, st_coef, st_beta = best
    fits["STRETCH"] = (st_rms, np.array([st_coef[0], st_coef[1], st_beta]), lambda x, c=st_coef, b=st_beta: c[0] + c[1] * x**b, 0.0)

    print(f"\nfits on m = {args.min_m}..{top} ({int(w.sum())} points), residual = RMS of ln|R_m|:")
    for name, (fit_rms, fit_coef, _, h_bits) in fits.items():
        params = ", ".join(f"{v:.4f}" for v in fit_coef)
        print(f"  {name:8s} params [{params}]  rms {fit_rms:.4f}  entropy {h_bits:.4f} bits/symbol")

    ratios = N[1:] / N[:-1]
    mm = m[1:]
    lr = np.log(ratios)
    sel = (mm >= args.min_m) & (mm <= top)
    coef_h, rms_h = fit_linear(np.column_stack([np.ones(sel.sum()), 1.0 / mm[sel]]), lr[sel])
    coef_b, rms_b = fit_linear(np.column_stack([np.ones(sel.sum()), np.log(mm[sel])]), np.log(mm[sel] * lr[sel]))
    print(
        f"\nlocal diagnostics on m = {args.min_m}..{top}:\n"
        f"  ln(ratio) = {coef_h[0]:.4f} + {coef_h[1]:.3f}/m   (POLYEXP reading: a = {coef_h[1]:.2f}, "
        f"entropy {coef_h[0] / math.log(2):.4f} bits, rms {rms_h:.4f})\n"
        f"  ln(a_m) = {coef_b[0]:.3f} + {coef_b[1]:.3f} ln m   (STRETCH reading: beta = {coef_b[1]:.3f}, rms {rms_b:.4f})"
    )

    print(f"\npredictions past the window (|R_m| predicted, ratio, and the recorded count with the error in ln when the record has it):")
    print("  m      " + "  ".join(f"{name:>28s}" for name in fits))
    prev = {name: float(np.exp(f[2](float(top)))) for name, f in fits.items()}
    for x in range(top + 1, top + args.predict + 1):
        cells = []
        for name, f in fits.items():
            val = float(np.exp(f[2](float(x))))
            actual = f"  {int(N[x - 1]):7d} {math.log(N[x - 1] / val):+.3f}" if x <= M else ""
            cells.append(f"{val:9.0f} {val / prev[name]:6.4f}{actual}")
            prev[name] = val
        print(f"{x:3d}    " + "  ".join(f"{c:>28s}" for c in cells))


if __name__ == "__main__":
    main()
