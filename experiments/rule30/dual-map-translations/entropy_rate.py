"""Block entropies of the zero-set response under random infinite tails versus finite seeds.

Measure-theoretic form of section 2: under the uniform measure on tails, a
countable image forces a response word of positive probability; a positive
entropy rate of the response process excludes that.  This script estimates
plug-in block entropies H_k of the first k zero-time responses (a) for
uniformly random tails and (b) for random width-16 seeds followed by zeros,
from N samples, and prints the increments H_k - H_(k-1).

Run:  uv run --no-project python entropy_rate.py DRIVE [N] [KMAX]
"""
import sys
import numpy as np

drive = [int(ch) for ch in sys.argv[1]]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 1 << 17
KMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 20
p = len(drive)
zt = [t for t in range(10 * KMAX) if drive[t % p] == 0][:KMAX]
T = zt[-1] + 1
W = T + 3
rng = np.random.default_rng(1)


def responses(rows):
    out = []
    for t in range(T):
        b = drive[t % p]
        if b == 0:
            out.append(rows[:, 0].copy())
        left = np.concatenate([np.full((rows.shape[0], 1), b, dtype=rows.dtype), rows[:, :-1]], axis=1)
        right = np.concatenate([rows[:, 1:], np.zeros((rows.shape[0], 1), dtype=rows.dtype)], axis=1)
        rows = (left ^ (rows | right))[:, :-1]
        rows = np.concatenate([rows, np.zeros((rows.shape[0], 1), dtype=rows.dtype)], axis=1)  # pad; last cell unused
    return np.stack(out, axis=1)


def entropies(resp):
    hs = []
    for k in range(1, resp.shape[1] + 1):
        words = np.packbits(resp[:, :k], axis=1, bitorder="little")
        _, counts = np.unique(words, axis=0, return_counts=True)
        q = counts / counts.sum()
        hs.append(float(-(q * np.log2(q)).sum()))
    return hs


random_tails = rng.integers(0, 2, size=(N, W), dtype=np.uint8)
finite = np.zeros((N, W), dtype=np.uint8)
finite[:, :16] = rng.integers(0, 2, size=(N, 16), dtype=np.uint8)
ha = entropies(responses(random_tails))
hb = entropies(responses(finite))
print(f"drive {''.join(map(str, drive))}, N={N}, zero times {zt[:6]}...{zt[-1]}")
print(" k   H_k(random tail)  inc     H_k(width-16 seed)  inc")
for k in range(len(ha)):
    ia = ha[k] - (ha[k - 1] if k else 0)
    ib = hb[k] - (hb[k - 1] if k else 0)
    print(f"{k+1:3d}   {ha[k]:7.3f}        {ia:5.3f}    {hb[k]:7.3f}           {ib:5.3f}")
