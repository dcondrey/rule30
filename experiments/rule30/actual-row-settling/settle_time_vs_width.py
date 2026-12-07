"""Settling time of random seeds under 0001 as a function of seed width.

Settling time = first step after which the zero-set response agrees with the
periodic pattern (period <= 8 in zero-time index) found on the last quarter of
the horizon.  Reports mean, 90th percentile and maximum per width.

Run:  uv run --no-project python settle_time_vs_width.py [N] [widths...]
"""
import sys
import numpy as np

word = [0, 0, 0, 1]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 40
WIDTHS = [int(x) for x in sys.argv[2:]] or [16, 32, 64, 128, 256]
rng = np.random.default_rng(31)


def run(seed, T):
    row = np.concatenate([seed, np.zeros(T + 3, dtype=np.uint8)])
    out, times = [], []
    for t in range(T):
        b = word[t % 4]
        if b == 0:
            out.append(row[0]); times.append(t)
        left = np.concatenate([[b], row[:-1]])
        right = np.concatenate([row[1:], [0]])
        row = left ^ (row | right)
    return np.array(out, dtype=np.uint8), times


def settle_time(rho, times):
    K = len(rho); q = 3 * K // 4
    for p in range(1, 9):
        if np.array_equal(rho[q:-p], rho[q + p:]):
            k = q
            while k - p >= 0 and rho[k - p] == rho[k]:
                k -= 1
            return times[k], p
    return None, None


for W in WIDTHS:
    T = max(4096, 64 * W)
    st, unsettled = [], 0
    for _ in range(N):
        seed = rng.integers(0, 2, size=W, dtype=np.uint8)
        rho, times = run(seed, T)
        s, p = settle_time(rho, times)
        if s is None:
            unsettled += 1
        else:
            st.append(s)
    st = np.array(st)
    print(f"W={W:4d} horizon {T:6d}: settled {len(st)}/{N}, settle time mean {st.mean():7.1f}, p90 {np.percentile(st, 90):7.1f}, max {st.max():6d}, max/W {st.max()/W:5.1f}", flush=True)
