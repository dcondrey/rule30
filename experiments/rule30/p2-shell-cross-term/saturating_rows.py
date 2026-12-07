"""Finite rows that agree with the lone seed on row-0 cells [-(2^K - 1), oo) and on the
centre column through time 2^K, yet whose centre word on shell K is all ones.

Construction (inverse-trace reconstruction, record 4df598efc9aa5d84): for a
left-permutive rule f(p, q, r) = p XOR g(q, r), fix the right half of row 0 to the
lone seed's, prescribe the centre column c_0..c_(T-1), T = 2^(K+1). The right
half-plane x >= 0 then evolves autonomously from the prescribed column; each
column -m is recovered from columns -m+1, -m+2 by p = out XOR g(q, r). Row-0 cells
left of -(T-1) are set to 0, so the row is finite.

Check (independent code path): forward simulation of the finite row on a full
window, compared with the prescribed column, and row-0 agreement with the lone
seed on [-(2^K - 1), oo). Shell-K top cross term Lambda(K, K-1) and I_K are reported
for the constructed row and for the lone seed.
"""
import json
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
RULES = {
    "rule30": lambda q, r: q | r,   # f = p XOR (q OR r)
    "rule90": lambda q, r: r,       # f = p XOR r
}


def forward(row, T, g, centre):
    """Centre column of a finite row (array, index centre = cell 0) for T steps."""
    pad = T + 2
    a = np.concatenate([np.zeros(pad, np.uint8), row, np.zeros(pad, np.uint8)])
    c0 = centre + pad
    out = np.empty(T, np.uint8)
    for t in range(T):
        out[t] = a[c0]
        p, q, r = a[:-2], a[1:-1], a[2:]
        nxt = np.zeros_like(a)
        nxt[1:-1] = p ^ g(q, r)
        a = nxt
    return out


def reconstruct(target, g):
    T = len(target)
    # right half-plane: R[t, j] = x_t(j), j = 0..T+1
    W = T + 2
    R = np.zeros((T, W), np.uint8)
    R[0, 0] = 1
    for t in range(T - 1):
        R[t, 0] = target[t]
        R[t + 1, 1:W - 1] = R[t, 0:W - 2] ^ g(R[t, 1:W - 1], R[t, 2:W])
    R[T - 1, 0] = target[T - 1]
    assert R[0, 0] == target[0] == 1
    # left columns: Lc[m] = column -m, valid for t <= T-1-m
    prev2, prev1 = R[:, 1].copy(), R[:, 0].copy()  # columns +1, 0
    left = np.zeros(T, np.uint8)  # left[m] = x_0(-m)
    for m in range(1, T):
        col = np.zeros(T, np.uint8)
        n = T - m  # valid times 0..n-1
        col[:n] = prev1[1:n + 1] ^ g(prev1[:n], prev2[:n])
        left[m] = col[0]
        prev2, prev1 = prev1, col
    row = np.concatenate([left[::-1][:-1], [1], np.zeros(T, np.uint8)])  # cells -(T-1)..T
    return row, T - 1


def shell_stats(bits, K):
    x = bits[1 << K:1 << (K + 1)].astype(np.int64) * 2 - 1
    n = len(x) // 2
    S = np.cumsum(x)
    Du = int(x[:n].sum())
    Av = int(np.cumsum(x[n:]).sum())
    return dict(I=int((S.astype(object) ** 2).sum()), Lambda_top=n * Du * Du + 2 * Du * Av,
                N3=(1 << K) ** 3)


def main():
    res = {}
    for name, g in RULES.items():
        res[name] = []
        for K in range(3, 12):
            T = 1 << (K + 1)
            seed = np.zeros(1, np.uint8) + 1
            lone = forward(seed, T, g, 0)
            target = lone.copy()
            target[1 << K:] = 1
            row, centre = reconstruct(target, g)
            got = forward(row, T, g, centre)
            ok_col = bool(np.array_equal(got, target))
            # row-0 agreement with the lone seed on cells [-(2^K - 1), oo)
            ok_row = bool(row[centre] == 1 and not row[centre - (1 << K) + 1:centre].any()
                          and not row[centre + 1:].any())
            support = int(np.flatnonzero(row).min()) - centre
            a, b = shell_stats(target, K), shell_stats(lone, K)
            rec = dict(K=K, column_reproduced=ok_col, agrees_on_row0_from_minus_2K_plus_1=ok_row,
                       leftmost_one=support,
                       constructed_Lambda_top_over_N3=a["Lambda_top"] / a["N3"],
                       constructed_I_over_N3=a["I"] / a["N3"],
                       lone_Lambda_top_over_N3=b["Lambda_top"] / b["N3"],
                       lone_I_over_N3=b["I"] / b["N3"])
            res[name].append(rec)
            print(name, rec, flush=True)
            if not (ok_col and ok_row):
                raise SystemExit("construction check failed")
    (HERE / "saturating-rows.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
