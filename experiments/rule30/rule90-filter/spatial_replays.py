"""Finite-record replays on the control rules 90, 150, 210 (and Rule 30 as the positive control).

1. Seed-loss census (r30-qw-seed-loss-census-t65536): relative_loss from quarter_wave_variance_loss.profile
   on the positive half-row x_1..x_t, 16 <= t <= horizon, dyadic 4 <= L <= sqrt(t); count losses below 1/4.
2. Row parity (r30-row-parity-delayed-collision, r30-row-parity-finite-word-universality): first time the
   seed {0, 2n-1} has odd row parity, and whether the triangular basis v_n(t) of the archive's construction
   exists for the rule, so that every word of length N+1 is realizable.
3. Orbit-window horizon (r30-p2-orbit-window-horizon-refuted-or-vacuous): for r <= 18 on the first T rows,
   killing pairs (equal (W_r(t), W_r(t+1)), unequal K_t) and, at lambda = 1, the set of rho values forced by
   consecutive returns of a window (the identity K_t - rho = h(W(t+1)) - h(W(t)) is satisfiable at lambda = 1
   iff there are no killing pairs and all returns force one rho).
"""
import argparse
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from spatial_identity import RULES, step, charges, weights, current  # noqa: E402
from quarter_wave_variance_loss import profile  # noqa: E402


def evolve(rule, T):
    n = 2 * T + 8
    x = np.zeros(n, dtype=np.int64)
    origin = T + 3
    x[origin] = 1
    rows = []
    for t in range(T + 1):
        rows.append(x)
        if t < T:
            x = step(rule, x)
    return rows, origin


def seed_loss(rule, horizon):
    rows, origin = evolve(rule, horizon)
    cases = 0
    below_quarter = []
    minima = {}
    for t in range(16, horizon + 1):
        bits = rows[t][origin + 1:origin + t + 1]
        lengths = [L for L in (4, 8, 16, 32, 64, 128, 256) if L * L <= t]
        for rec in profile(bits, lengths):
            cases += 1
            if rec["relative_loss"] is None:
                continue
            loss = Fraction(rec["relative_loss"])
            L = rec["L"]
            if L not in minima or loss < minima[L][0]:
                minima[L] = (loss, t)
            if loss < Fraction(1, 4):
                below_quarter.append((t, L, str(loss)))
    return cases, minima, below_quarter


def parity_first_time(rule, n, tmax):
    d = 2 * n - 1
    L = 2 * tmax + d + 8
    x = np.zeros(L, dtype=np.int64)
    x[tmax + 3] = 1
    x[tmax + 3 + d] = 1
    word = []
    for t in range(tmax + 1):
        word.append(int(x.sum()) & 1)
        x = step(rule, x)
    first = next((t for t, v in enumerate(word) if v), None)
    return first, word


def parity_words(rule, N):
    """v_n(t) for the archive's seeds s_0={0}, s_n={0,2n-1}; triangular iff v_n(t)=0 for t<n, v_n(n)=1."""
    V = []
    for n in range(N + 1):
        if n == 0:
            L = 2 * N + 8
            x = np.zeros(L, dtype=np.int64)
            x[N + 3] = 1
            w = []
            for t in range(N + 1):
                w.append(int(x.sum()) & 1)
                x = step(rule, x)
            V.append(w)
        else:
            V.append(parity_first_time(rule, n, N)[1])
    triangular = all(V[n][t] == 0 for n in range(N + 1) for t in range(n)) and all(V[n][n] == 1 for n in range(N + 1))
    # rank over F_2 of the (N+1)x(N+1) matrix = number of realizable words is 2^rank (XOR of separated copies)
    M = [row[:] for row in V]
    rank = 0
    cols = N + 1
    for c in range(cols):
        piv = next((r for r in range(rank, len(M)) if M[r][c]), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        for r in range(len(M)):
            if r != rank and M[r][c]:
                M[r] = [a ^ b for a, b in zip(M[r], M[rank])]
        rank += 1
    return triangular, rank, V


def window_horizon(rule, T, rmax=18):
    rows, origin = evolve(rule, T)
    wq = weights("quarter", T + 8)
    K = np.zeros(T + 1, dtype=np.int64)
    W = np.zeros(T + 1, dtype=object)
    pw = [1 << i for i in range(2 * rmax + 1)]
    for t in range(T + 1):
        x = rows[t]
        K[t] = current(wq, charges(rule, x), origin)
        seg = x[origin - rmax:origin + rmax + 1]
        W[t] = int(sum(int(b) << i for i, b in enumerate(seg)))
    out = {}
    for r in range(0, rmax + 1):
        shift = rmax - r
        mask = (1 << (2 * r + 1)) - 1
        Wr = [(int(w) >> shift) & mask for w in W]
        pairs = {}
        killing = 0
        for t in range(T):
            key = (Wr[t], Wr[t + 1])
            if key in pairs:
                if pairs[key] != K[t]:
                    killing += 1
            else:
                pairs[key] = K[t]
        # returns: consecutive occurrences of the same window
        last = {}
        rhos = set()
        csum = np.concatenate(([0], np.cumsum(K[:T])))
        for t in range(T + 1):
            w = Wr[t]
            if w in last:
                t1 = last[w]
                rhos.add(Fraction(int(csum[t] - csum[t1]), t - t1))
            last[w] = t
        out[r] = {"distinct_windows": len(set(Wr)), "killing_pairs": killing,
                  "rho_from_returns": sorted(rhos) if len(rhos) <= 4 else f"{len(rhos)} distinct values"}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loss-horizon", type=int, default=4096)
    ap.add_argument("--window-T", type=int, default=1 << 14)
    ap.add_argument("--parity-N", type=int, default=6)
    args = ap.parse_args()
    for rule in (30, 150, 90, 210):
        print(f"## rule {rule}")
        cases, minima, below = seed_loss(rule, args.loss_horizon)
        print(f"  seed-loss census 16<=t<={args.loss_horizon}: {cases} cases; losses below 1/4: {len(below)}"
              f"{' e.g. ' + str(below[:4]) if below else ''}")
        print("  minimum loss by L: " + " ".join(f"L={L}:{str(m[0])}({float(m[0]):.3f})@t={m[1]}" for L, m in sorted(minima.items())))
        firsts = [parity_first_time(rule, n, 2 * n + 4)[0] for n in range(1, 21)]
        print(f"  row parity: first odd-parity time for seed {{0,2n-1}}, n=1..20: {firsts}")
        tri, rank, V = parity_words(rule, args.parity_N)
        print(f"  parity basis v_n(t), N={args.parity_N}: triangular={tri}, F2-rank={rank} of {args.parity_N + 1} "
              f"(realizable words by separated XOR: 2^{rank}); rows: {[''.join(map(str, v)) for v in V]}")
        wh = window_horizon(rule, args.window_T)
        print(f"  orbit-window test T={args.window_T}:")
        for r, d in wh.items():
            if r in (0, 1, 2, 4, 8, 12, 16, 18):
                print(f"    r={r}: {d}")
        print()


if __name__ == "__main__":
    sys.exit(main())
