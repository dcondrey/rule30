"""Temporal empirical laws of the singleton orbit near the origin for Rules 30,
90, 150, 210: what the initial-prefix accumulation measures of the controls are,
and which hypotheses of the P2 limiting-measure theorems they satisfy.

For each rule and T in {2^10, 2^12, 2^14}, the window x_[-3,3] of F^t(delta_0) is
tabulated over t < T. Reported: the mass of the all-zero and all-one windows, the
centre-one frequency, the number of distinct windows and the top patterns.

Run: uv run --no-project python experiments/rule30/rule90-filter/energy_control_limits.py
"""
from __future__ import annotations

from collections import Counter

import numpy as np

G = {
    30: lambda b, c: b | c,
    90: lambda b, c: c,
    150: lambda b, c: b ^ c,
    210: lambda b, c: (1 - b) & c,
}


def run(rule, T, half=3):
    g = G[rule]
    W = 2 * T + 2 * half + 5
    x = np.zeros(W, dtype=np.uint8)
    o = W // 2
    x[o] = 1
    cnt = Counter()
    for t in range(T):
        cnt[tuple(x[o - half:o + half + 1].tolist())] += 1
        left = np.roll(x, 1)
        right = np.roll(x, -1)
        x = left ^ g(x, right)
    return cnt


def main():
    for rule in (30, 90, 150, 210):
        for k in (10, 12, 14):
            T = 1 << k
            cnt = run(rule, T)
            zero = cnt[(0,) * 7] / T
            one = cnt[(1,) * 7] / T
            centre = sum(c for w, c in cnt.items() if w[3] == 1) / T
            top = cnt.most_common(3)
            print(f"Rule {rule} T=2^{k}: P[window 0^7]={zero:.5f} P[1^7]={one:.5f} P[centre=1]={centre:.5f} distinct windows={len(cnt)} top={[(''.join(map(str,w)), round(c/T,4)) for w,c in top]}")
            if k == 14:
                site = [sum(c for w, c in cnt.items() if w[3 + d] == 1) / T for d in (-3, -2, -1, 0, 1, 2, 3)]
                iso = {kk: sum(c for w, c in cnt.items() if w[3] == 1 and all(w[3 + d] == 0 for d in range(-kk, kk + 1) if d != 0)) / T for kk in (1, 2, 3)}
                print(f"   one-frequency by site x_(-3..3): {[round(v,4) for v in site]} (spatial stationarity needs equal entries); P[isolated centre one, radius k]: {iso}")


if __name__ == "__main__":
    main()
