"""Over all seeds y of width W (zeros beyond W), drive 01 from time 0: depth d(y) = first k > W with x_(-k)(0) = 1,
minus W. If the alternating tail were sustained by a finite configuration with support [-W, W] the reconstructed
left row would vanish beyond -W; d(y) is the per-seed refutation depth. Reports the distribution and its maximum."""
import sys
from left_reconstruct import left_row
for W in map(int, sys.argv[1:]):
    cap = 4 * W + 40
    hist = {}; worst = (0, None)
    for y in range(1 << W):
        L = left_row(y, '01', W + cap)
        k = next((k for k in range(W + 1, W + cap + 1) if L[k - 1] == 1), None)
        d = None if k is None else k - W
        hist[d] = hist.get(d, 0) + 1
        if d is not None and d > worst[0]: worst = (d, y)
    print(f"W={W}: depth histogram {dict(sorted(hist.items(), key=lambda kv: (kv[0] is None, kv[0])))}; max depth {worst[0]} at seed {worst[1]:0{W}b}"
          f"; expected max for a fair-coin left row ~ log2(2^W) = {W}")
