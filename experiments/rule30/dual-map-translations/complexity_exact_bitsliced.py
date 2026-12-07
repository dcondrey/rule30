"""Exact p(k) for the zero-set response language by big-int bit-slicing (memory-light).

Run:  uv run --no-project python complexity_exact_bitsliced.py DRIVE KMAX
"""
import sys
import numpy as np
from shielding_zero_set import masks

drive = [int(ch) for ch in sys.argv[1]]
KMAX = int(sys.argv[2])
p = len(drive)
zt = [t for t in range(20 * KMAX) if drive[t % p] == 0][:KMAX]


def truth_to_bool(x, nbits):
    b = x.to_bytes((nbits + 7) // 8, "little")
    return np.unpackbits(np.frombuffer(b, dtype=np.uint8), bitorder="little")[:nbits].astype(bool)


for k in range(KMAX, KMAX + 1):
    FREE = zt[k - 1] + 1
    full, fm = masks(FREE)
    cells = list(fm)
    words = np.zeros(1 << FREE, dtype=np.int64)
    j = 0
    for t in range(zt[k - 1] + 1):
        b = drive[t % p]
        if b == 0:
            words |= truth_to_bool(cells[0], 1 << FREE).astype(np.int64) << j
            j += 1
        bb = full if b else 0
        cells = [(bb if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
    u, c = np.unique(words, return_counts=True)
    print(f"drive {sys.argv[1]}: k={k} (t<={zt[k-1]}, {FREE} cells, exact): p(k)={len(u)}; "
          f"largest fibre fraction {c.max()/c.sum():.4f}; words with fibre fraction >= 1/64: {(c >= c.sum()/64).sum()}", flush=True)
