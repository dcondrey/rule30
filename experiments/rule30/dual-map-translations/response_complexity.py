"""Complexity function of the zero-set response language under a periodic drive.

p(k) = number of distinct words (x_1(tau_0), ..., x_1(tau_(k-1))) over all
infinite tails, tau_j the zero times.  The word depends on cells 1..tau_(k-1)+1
only, so p(k) is exact by enumerating all 2^(tau_(k-1)+1) prefixes (numpy,
vectorised) while that is at most 2^EXACT_BITS; beyond that the count of
distinct words among N random tails is a lower bound.

Run:  uv run --no-project python response_complexity.py DRIVE [KMAX] [EXACT_BITS] [N]
"""
import sys
import numpy as np

drive = [int(ch) for ch in sys.argv[1]]
KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 24
EXACT_BITS = int(sys.argv[3]) if len(sys.argv) > 3 else 22
N = int(sys.argv[4]) if len(sys.argv) > 4 else 1 << 18
p = len(drive)
zt = [t for t in range(20 * KMAX) if drive[t % p] == 0][:KMAX]


def words(rows, kmax):
    """Response words (as int64) for the first kmax zero times; rows: (n, W) uint8."""
    T = zt[kmax - 1] + 1
    out = np.zeros(rows.shape[0], dtype=np.int64)
    j = 0
    for t in range(T):
        b = drive[t % p]
        if b == 0:
            out |= rows[:, 0].astype(np.int64) << j
            j += 1
        left = np.concatenate([np.full((rows.shape[0], 1), b, dtype=np.uint8), rows[:, :-1]], axis=1)
        right = np.concatenate([rows[:, 1:], np.zeros((rows.shape[0], 1), dtype=np.uint8)], axis=1)
        rows = (left ^ (rows | right))
    return out


if __name__ == "__main__":
    print(f"drive {''.join(map(str, drive))}: k, last zero time, p(k) [exact or sampled lower bound], log2 p(k)")
    rng = np.random.default_rng(2)
    for k in range(1, KMAX + 1):
        bits = zt[k - 1] + 1
        if bits <= EXACT_BITS:
            n = 1 << bits
            idx = np.arange(n, dtype=np.int64)
            rows = ((idx[:, None] >> np.arange(bits + 2)[None, :]) & 1).astype(np.uint8)  # cells beyond `bits` are 0 (unused)
            w = words(rows, k)
            cnt = len(np.unique(w))
            tag = "exact"
        else:
            rows = rng.integers(0, 2, size=(N, bits + 2), dtype=np.uint8)
            w = words(rows, k)
            cnt = len(np.unique(w))
            tag = f"sampled N={N}"
        print(f"  {k:3d}  t={zt[k-1]:3d}  p={cnt:8d}  log2={np.log2(cnt):6.2f}  {tag}", flush=True)
