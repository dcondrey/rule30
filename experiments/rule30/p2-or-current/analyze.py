"""Shell statistics for the preregistered candidates S1-S4 (PREREGISTRATION.md).

Reads the orbit_cols.c outputs from SCRATCH_DIR: r30_22_{cols,PK}.bin and
r{90,150,210}_20_cols.bin. Writes shells.json beside this script.

Conventions. A(T) = sum_(t<T) c_t. Run, gap and density statistics use the
shell [2^(k-1), 2^k) of start times, k >= 1. D_k, S_k use the convention of
RESULTS-p2-coarse-energy-and-or-pairing.md: N = 2^k, times N..2N-1, pairs
(N+2s, N+2s+1). The source is a_t = c_t (1 - x_1^t).

Usage: uv run python analyze.py SCRATCH_DIR
"""

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def runs(bits: np.ndarray, value: int):
    """Start times and lengths of maximal runs of `value` (runs touching the end are truncated)."""
    x = (bits == value).astype(np.int8)
    d = np.diff(np.concatenate([[0], x, [0]]))
    starts = np.nonzero(d == 1)[0]
    ends = np.nonzero(d == -1)[0]
    return starts, ends - starts


def shell_max(starts: np.ndarray, lengths: np.ndarray, kmax: int):
    out = {}
    for k in range(1, kmax + 1):
        lo, hi = 1 << (k - 1), 1 << k
        m = (starts >= lo) & (starts < hi)
        out[k] = int(lengths[m].max()) if m.any() else 0
    return out


def column_stats(cols: np.ndarray, kmax: int) -> dict:
    c = (cols & 1).astype(np.int64)
    r = ((cols >> 2) & 1).astype(np.int64)
    a = c * (1 - r)
    T = len(c)
    s0, l0 = runs(c, 0)
    s1, l1 = runs(c, 1)
    # source gaps: zero-runs of a
    sg, lg = runs(a, 0)
    run0, run1, gap = shell_max(s0, l0, kmax), shell_max(s1, l1, kmax), shell_max(sg, lg, kmax)
    Acum = np.concatenate([[0], np.cumsum(c)])
    shells = []
    for k in range(1, kmax + 1):
        lo, hi = 1 << (k - 1), min(1 << k, T)
        Ts = np.arange(max(lo, 1), hi + 1)
        ratio = Acum[Ts] / Ts
        row = {
            "k": k,
            "shell": [lo, hi],
            "c_density": float(c[lo:hi].mean()),
            "source_density": float(a[lo:hi].mean()),
            "A_over_T_min": float(ratio.min()),
            "A_over_T_max": float(ratio.max()),
            "longest_0run": run0[k],
            "longest_1run": run1[k],
            "longest_source_gap": gap[k],
        }
        N = 1 << k
        if 2 * N <= T:
            seg = c[N : 2 * N]
            D = int((seg[0::2] != seg[1::2]).sum())
            row["D_k"], row["S_k"] = D, N // 2 - D
            row["min_DS_over_half_N"] = min(D, N // 2 - D) / (N / 2)
        shells.append(row)
    windows = {}
    for e in (10, 12, 14, 16, 18):
        L = 1 << e
        if L >= T:
            continue
        w = (Acum[L:] - Acum[:-L]) / L
        windows[str(L)] = {"min": float(w.min()), "max": float(w.max()), "argmin": int(w.argmin()), "argmax": int(w.argmax())}
    return {"T": T, "A_T": int(c.sum()), "shells": shells, "window_density": windows}


def main() -> None:
    scratch = Path(sys.argv[1])
    out = {}
    cols = np.fromfile(scratch / "r30_22_cols.bin", dtype=np.uint8)
    out["rule30"] = column_stats(cols, 22)
    # gate: centre against the archived 8388608-bit centre column (little-endian bit order)
    ref = np.unpackbits(np.fromfile(REPO / "experiments/rule30-subword-extended/rule30_center_8388608.bin", dtype=np.uint8), bitorder="little")
    out["rule30"]["centre_bin_mismatches"] = int((ref[: len(cols)] != (cols & 1)).sum())
    pk = np.fromfile(scratch / "r30_22_PK.bin", dtype=np.int32).reshape(-1, 2).astype(np.int64)
    c = (cols & 1).astype(np.int64)
    T = len(pk)
    Acum = np.concatenate([[0], np.cumsum(c[:T])])
    Kcum = np.concatenate([[0], np.cumsum(pk[:, 1])])
    t = np.arange(1, T)
    ident = (2 * Acum[1:T] - t) - (2 * pk[1:T, 0] + 2 * Kcum[1:T] - t)
    cur = (2 * Kcum[1:T] - t) / 2.0  # sum_(s<t)(K_s - 1/2)
    big = t >= 1024
    out["rule30"]["current"] = {
        "T": T,
        "identity_failures": int((ident != 0).sum()),
        "max_abs_current_over_t_for_t>=1024": float(np.abs(cur[big] / t[big]).max()),
        "max_abs_P_over_t_for_t>=1024": float(np.abs(pk[1:T, 0][big] / t[big]).max()),
        "max_abs_P": int(np.abs(pk[:, 0]).max()),
        "max_abs_current": float(np.abs(cur).max()),
        "final": {"2A-T": int(2 * Acum[T - 1] - (T - 1)), "P": int(pk[T - 1, 0]), "sumK_minus_half_times2": int(2 * Kcum[T - 1] - (T - 1))},
    }
    for rule in (90, 150, 210):
        cc = np.fromfile(scratch / f"r{rule}_20_cols.bin", dtype=np.uint8)
        out[f"rule{rule}"] = column_stats(cc, 20)
    (HERE / "shells.json").write_text(json.dumps(out, indent=1) + "\n")
    hdr = "k  c_dens  src_dens  A/T_min  A/T_max  run0 run1 srcgap  minDS"
    for name in ("rule30", "rule90", "rule150", "rule210"):
        print("==", name, "T", out[name]["T"])
        print(hdr)
        for s in out[name]["shells"]:
            if s["k"] < 8:
                continue
            print(
                f"{s['k']:2d} {s['c_density']:.4f} {s['source_density']:.4f} {s['A_over_T_min']:.4f} {s['A_over_T_max']:.4f}"
                f" {s['longest_0run']:5d} {s['longest_1run']:5d} {s['longest_source_gap']:6d} {s.get('min_DS_over_half_N', float('nan')):.4f}"
            )
        print("windows", out[name]["window_density"])
    print("current", json.dumps(out["rule30"]["current"]))
    print("centre_bin_mismatches", out["rule30"]["centre_bin_mismatches"])


if __name__ == "__main__":
    main()
