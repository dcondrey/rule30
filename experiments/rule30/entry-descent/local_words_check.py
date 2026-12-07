"""Exact check of the local bad-event constraints at 0111: b_k = x_1(4k) over n consecutive blocks
depends only on cells 1..4(n-1)+1 at the first block, so enumerating those prefixes is exhaustive.
Checks: no 11 (n = 2), no 010001 (n = 6), at most 3 ones in any 6 blocks. Writes local_words_check.json.
"""
import json
from pathlib import Path
import numpy as np


def words(n):
    L = 4 * (n - 1) + 1
    y = np.arange(1 << L, dtype=np.int64)
    out = np.zeros(1 << L, dtype=np.int64)
    width = L
    for k in range(n):
        out |= (y & 1) << k
        for c in (0, 1, 1, 1):
            y = ((y << 1) | c) ^ (y | (y >> 1))
            width += 1
            y &= (1 << width) - 1
    return set(np.unique(out).tolist())


w2, w6 = words(2), words(6)
res = dict(has_11=3 in w2, has_010001=any(w == 0b100010 for w in w6),
           max_ones_in_6=max(bin(w).count("1") for w in w6), words_6=len(w6))
print(res)
Path(__file__).with_suffix(".json").write_text(json.dumps(res) + "\n")
