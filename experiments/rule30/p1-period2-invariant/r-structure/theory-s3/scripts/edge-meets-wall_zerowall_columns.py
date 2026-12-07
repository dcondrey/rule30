"""Depth of zero-wall columns in the diagram reconstructed from a fixed demand rho.

For a fixed rho the zero-wall diagram is reconstructed leftward from c_(2k) = 1 - rho_k,
c_(2k+1) = 1. Column -m is a zero wall for i <= -m-1 from time t0 on iff it has no 11 in
time at t >= t0. Statement (Z-inf'): sup_m (m - L(m)) = infinity, where L(m) is the time of
the last 11 in column -m. It implies S3 for the class of rho tested (see the attempt
document, step 8). For each rho this script reports, over m <= M, the columns with no 11
in their checkable window and the maximum of m - L(m) - 1 (the largest seed width that
column -m alone would exclude).

usage: uv run --no-project --with numpy python edge-meets-wall_zerowall_columns.py [M] [SEEDS]
"""
import sys
import numpy as np

M = int(sys.argv[1]) if len(sys.argv) > 1 else 600
SEEDS = int(sys.argv[2]) if len(sys.argv) > 2 else 10
N = 3 * M  # rho length; column -m is checkable for t <= 2N - m - 1
rng = np.random.default_rng(20260916)


def random_hc(n, no5=False):
    out = np.zeros(n, dtype=np.uint8)
    run0 = 0
    for i in range(n):
        if i > 0 and out[i - 1] == 1:
            out[i] = 0
        elif no5 and run0 == 4:
            out[i] = 1
        else:
            out[i] = rng.integers(0, 2)
        run0 = run0 + 1 if out[i] == 0 else 0
    return out


def period5_defects(n, p_defect):
    base = np.tile(np.array([0, 0, 0, 0, 1], dtype=np.uint8), n // 5 + 1)[:n]
    out = base.copy()
    for i in range(1, n - 1):
        if rng.random() < p_defect and out[i - 1] == 0 and out[i + 1] == 0:
            out[i] ^= 1
    # keep hard-core
    for i in range(1, n):
        if out[i] == 1 and out[i - 1] == 1:
            out[i] = 0
    return out


def periodic(word, n):
    w = np.array([int(ch) for ch in word], dtype=np.uint8)
    return np.tile(w, n // len(w) + 1)[:n]


def reconstruct_columns(rho, mmax):
    n = len(rho)
    T = 2 * n
    c = np.ones(T, dtype=np.uint8)
    c[0::2] = 1 - rho
    prev = np.zeros(T, dtype=np.uint8)
    cur = c
    cols = [None, cur]
    for m in range(1, mmax):
        Tm = len(cur) - 1
        nxt = cur[1:Tm + 1] ^ (cur[:Tm] | prev[:Tm])
        cols.append(nxt)
        prev, cur = cur, nxt
    return cols


def analyse(name, rho):
    cols = reconstruct_columns(rho, M)
    no11 = []
    best = (0, None)
    excl = []
    for m in range(1, M + 1):
        a = cols[m]
        e = np.nonzero((a[:-1] == 1) & (a[1:] == 1))[0]
        if len(e) == 0:
            no11.append(m)
            L = -1
        else:
            L = int(e[-1])
        width_excluded = m - L - 1
        excl.append(width_excluded)
        if width_excluded > best[0]:
            best = (width_excluded, m)
    excl = np.array(excl)
    tail = excl[M // 2:]
    # distance from the last 11 of column -m to the end of its checkable window, m >= 5
    ends = np.array([len(cols[m]) - 2 for m in range(5, M + 1)])
    lasts = np.array([m - excl[m - 1] - 1 for m in range(5, M + 1)])
    slack = ends - lasts
    print(f"{name}: no-11 columns (checkable window) = {no11[:12]}{' ...' if len(no11) > 12 else ''} count={len(no11)}; "
          f"max(m - L(m) - 1) = {best[0]} at m={best[1]}; over m in [{M // 2},{M}]: max={tail.max()} median={np.median(tail):.0f}; "
          f"window end minus last 11, m>=5: max={slack.max()} median={np.median(slack):.0f}")
    return best[0], len(no11)


def main():
    print(f"M={M} N={N} SEEDS={SEEDS}")
    for word in ["01", "001", "00001", "1000010", "0001"]:
        analyse(f"periodic {word}", periodic(word, N))
    summary = {}
    for cls, gen in [("random hard-core", lambda: random_hc(N)),
                     ("random hard-core no 00000", lambda: random_hc(N, True)),
                     ("period-5 with defects p=0.05", lambda: period5_defects(N, 0.05)),
                     ("period-5 with defects p=0.01", lambda: period5_defects(N, 0.01)),
                     ("random all rho", lambda: rng.integers(0, 2, N).astype(np.uint8))]:
        bests, counts = [], []
        for s in range(SEEDS):
            b, cnt = analyse(f"{cls} #{s}", gen())
            bests.append(b)
            counts.append(cnt)
        summary[cls] = (max(bests), np.median(bests), max(counts))
    print("\nSUMMARY: class -> (max over seeds of max_m (m - L(m) - 1), median, max count of no-11 columns m <= M)")
    for k, v in summary.items():
        print(f"  {k}: max={v[0]} median={v[1]:.0f} no11count={v[2]}")


if __name__ == "__main__":
    main()
