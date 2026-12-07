"""Factor counts p(n) of a 0/1 text sequence for lengths beyond 64 (the uint64 windows of h0_factors.c stop there).

Reads the sequence written by h0_factors (h_0(s) = x_1(2s) of the empty seed under the alternating drive, one
character per sample) and prints, for each n, the number of distinct length-n factors among the S - n + 1 windows,
by packing every window into bytes and counting distinct rows. A count near S - n + 1 is saturated by the sample and
is a lower bound only. Usage: h0_factor_counts.py bitsfile n1 n2 ..."""
import sys, numpy as np
from numpy.lib.stride_tricks import sliding_window_view
text = open(sys.argv[1], "rb").read().strip()
bits = (np.frombuffer(text, dtype=np.uint8) - 48).astype(np.uint8)
S = len(bits)
print(f"sequence of {S} samples, density {bits.mean():.6f}")
for n in map(int, sys.argv[2:]):
    win = sliding_window_view(bits, n)
    packed = np.packbits(win, axis=1)
    distinct = np.unique(packed, axis=0).shape[0]
    print(f"p({n}) = {distinct}  (windows {S - n + 1}{', SATURATED' if distinct > 0.9 * (S - n + 1) else ''})", flush=True)
