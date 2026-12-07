"""Exact rho windows at which column -8 (the next candidate zero wall after -4) carries a 11.

Under (L1), s(t,-8) reads rho_(ceil(t/2))..rho_(floor((t+7)/2)), so a 11 at (2k, 2k+1) is a
function of rho_k..rho_(k+4) and a 11 at (2k+1, 2k+2) of rho_(k+1)..rho_(k+5). This script
lists the hard-core windows that produce them, and the same for column -5, -6, -7 (the
columns between the two candidates), by exhaustive enumeration of rho words of length 9.

usage: uv run --no-project --with numpy python edge-meets-wall_col8_windows.py
"""
import numpy as np

N = 9


def words(n):
    v = np.arange(1 << n, dtype=np.int64)
    return ((v[:, None] >> np.arange(n)[None, :]) & 1).astype(np.uint8)


def reconstruct(rho, mmax):
    W, n = rho.shape
    T = 2 * n
    c = np.ones((W, T), dtype=np.uint8)
    c[:, 0::2] = 1 - rho
    cols = {0: np.zeros((W, T), dtype=np.uint8), 1: c}
    for m in range(1, mmax):
        a, b = cols[m], cols[m - 1]
        Tm = a.shape[1] - 1
        cols[m + 1] = a[:, 1:Tm + 1] ^ (a[:, :Tm] | b[:, :Tm])
    return cols


def main():
    rho = words(N)
    hc = ~np.any((rho[:, :-1] == 1) & (rho[:, 1:] == 1), axis=1)
    rho = rho[hc]
    cols = reconstruct(rho, 9)
    print(f"hard-core rho words of length {N}: {len(rho)}")
    for m in [5, 6, 7, 8]:
        a = cols[m]
        for t in [0, 1]:
            lo, hi = (t + 1) // 2, (t + m) // 2
            eleven = (a[:, t] == 1) & (a[:, t + 1] == 1)
            wins = sorted({"".join(str(x) for x in r[lo:hi + 1]) for r in rho[eleven]})
            allw = sorted({"".join(str(x) for x in r[lo:hi + 1]) for r in rho})
            print(f"column -{m}, 11 at t=({t},{t + 1}) reads rho[{lo}..{hi}]: {len(wins)} of {len(allw)} hard-core windows: {wins}")


if __name__ == "__main__":
    main()
