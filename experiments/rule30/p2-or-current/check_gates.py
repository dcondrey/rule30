"""Regression gates for orbit_cols.c output.

Independent implementation: Python big-integer rows (bit i of an int is cell
i - offset), scalar q_i loops for K and P. Checks columns -1..2 and P, K for
t < n_small on every rule, the T = 131072 numbers of
RESULTS-quarter-wave-current-target.md, the identity
A(T) - T/2 = P_T + sum_(t<T)(K_t - 1/2) at every T < len(PK), and the centre
against experiments/rule30-subword-extended/rule30_center_8388608.bin.

Usage: uv run python check_gates.py SCRATCH_DIR
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def step(row: int, width: int, rule: int) -> int:
    mask = (1 << width) - 1
    left = (row << 1) & mask  # bit i holds x_(i-1)
    right = row >> 1  # bit i holds x_(i+1)
    if rule == 30:
        return left ^ (row | right)
    if rule == 90:
        return left ^ right
    if rule == 150:
        return left ^ row ^ right
    return left ^ (right & ~row & mask)  # 210


def scalar_orbit(rule: int, n: int):
    off = n + 4
    width = 2 * off + 1
    row = 1 << off
    out = []
    for _ in range(n):
        x = lambda i: (row >> (i + off)) & 1  # noqa: E731
        P = sum(x(4 * m + 1) - x(4 * m + 3) for m in range(n // 4 + 2))
        q = lambda i: 2 * x(i) * (x(i + 1) | x(i + 2)) + x(i + 1) * x(i + 2)  # noqa: E731
        K = sum(q(4 * m) - q(4 * m + 2) for m in range(n // 4 + 2))
        out.append((x(0), x(-1), x(1), x(2), P, K))
        row = step(row, width, rule)
    return out


def main() -> None:
    scratch = Path(sys.argv[1])
    report = {}
    n_small = 600
    for rule in (30, 90, 150, 210):
        cols = np.fromfile(scratch / f"small{rule}_cols.bin", dtype=np.uint8)
        pk = np.fromfile(scratch / f"small{rule}_PK.bin", dtype=np.int32).reshape(-1, 2)
        ref = scalar_orbit(rule, n_small)
        bad = 0
        for t, (c, l, r, s, P, K) in enumerate(ref):
            b = int(cols[t])
            got = (b & 1, (b >> 1) & 1, (b >> 2) & 1, (b >> 3) & 1, int(pk[t, 0]), int(pk[t, 1]))
            bad += got != (c, l, r, s, P, K)
        report[f"scalar_vs_c_rule{rule}_t<{n_small}_mismatches"] = bad

    cols = np.fromfile(scratch / "r30_17_cols.bin", dtype=np.uint8)
    pk = np.fromfile(scratch / "r30_17_PK.bin", dtype=np.int32).reshape(-1, 2).astype(np.int64)
    c = (cols & 1).astype(np.int64)
    T = 131072
    A = int(c[:T].sum())
    # P_T needs row T; the file holds rows 0..T-1, so use the identity at T-1 and one more step
    sumK = int(pk[:T, 1].sum())
    # identity at every T' < T: 2A(T') - T' = 2 P_T' + 2 sum_(t<T') K_t - T'
    Acum = np.concatenate([[0], np.cumsum(c)])
    Kcum = np.concatenate([[0], np.cumsum(pk[:, 1])])
    Tp = np.arange(1, T)
    lhs = 2 * Acum[1:T] - Tp
    rhs = 2 * pk[1:T, 0] + 2 * Kcum[1:T] - Tp
    report["identity_failures_T<131072"] = int((lhs != rhs).sum())
    P_T = (2 * A - T - (2 * sumK - T)) // 2
    report["T131072"] = {"2A-T": 2 * A - T, "2sumK-T": 2 * sumK - T, "P_T_from_identity": P_T}
    report["T131072_matches_quarter_wave_doc"] = (2 * A - T, 2 * sumK - T, P_T) == (-138, -382, 122)

    ref_bin = REPO / "experiments/rule30-subword-extended/rule30_center_8388608.bin"
    raw = np.fromfile(ref_bin, dtype=np.uint8)
    best = None
    for order in ("little", "big"):
        bits = np.unpackbits(raw, bitorder=order)
        for shift in (0, 1):
            m = min(len(bits) - shift, T)
            mism = int((bits[shift : shift + m] != c[:m]).sum())
            if best is None or mism < best[2]:
                best = (order, shift, mism, m)
    report["center_bin_best_alignment"] = {"bitorder": best[0], "index_shift": best[1], "mismatches": best[2], "compared": best[3]}
    print(json.dumps(report, indent=1))
    (HERE / "gates.json").write_text(json.dumps(report, indent=1) + "\n")


if __name__ == "__main__":
    main()
