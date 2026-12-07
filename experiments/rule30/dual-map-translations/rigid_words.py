"""Rigid response words: response prefixes with a unique continuation over all tails.

The zero-set responses of all infinite tails form a compact set X_c (image of
Cantor space under a continuous map), invariant under the shift by one period
of the drive, i.e. a subshift of {0,1}^N in the zero-time index.  If every
tail settles, X_c is a countable compact set, hence scattered: its isolated
points are dense.  An isolated point is a response with a finite prefix w
such that every tail producing w produces the same entire response.  Proxy
computed here, exactly: for prefix length k0 and extension length K, the
number of k0-words all of whose tails agree on the response through K ("rigid
to K"), out of p(k0).

Run:  uv run --no-project python rigid_words.py DRIVE [K] [EXACT_BITS]
"""
import sys
import numpy as np
from response_complexity import words, zt  # noqa: E402  (module parses argv[1] as the drive)

K = int(sys.argv[2]) if len(sys.argv) > 2 else 11
bits = zt[K - 1] + 1
n = 1 << bits
idx = np.arange(n, dtype=np.int64)
rows = ((idx[:, None] >> np.arange(bits + 2)[None, :]) & 1).astype(np.uint8)
w = words(rows, K)
print(f"drive {sys.argv[1]}: K={K} (t<={zt[K-1]}, {bits} cells exact), p(K)={len(np.unique(w))}")
print(" k0   p(k0)   rigid-to-K   fraction")
for k0 in range(1, K):
    pre = w & ((1 << k0) - 1)
    pairs = np.unique(np.stack([pre, w], axis=1), axis=0)
    _, cnt = np.unique(pairs[:, 0], return_counts=True)
    rigid = int((cnt == 1).sum())
    print(f" {k0:2d}   {len(cnt):5d}   {rigid:6d}       {rigid/len(cnt):5.2f}")
