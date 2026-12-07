"""Number of distinct length-(N+1) centre-trace prefixes among the nonzero
Rule 30 rows with support in [-W,W] (diagnostic for the census slope)."""
import math
import sys

N = int(sys.argv[2]) if len(sys.argv) > 2 else 96
for W in range(1, int(sys.argv[1]) + 1):
    mask_shift = N + W + 2
    seen = set()
    for s in range(1, 1 << (2 * W + 1)):
        x = s << mask_shift  # bit (mask_shift + i) holds cell i - W
        center = mask_shift + W
        tr = 0
        for t in range(N + 1):
            tr |= (x >> center & 1) << t
            x = (x << 1) ^ (x | (x >> 1))  # bit k: left neighbour is bit k-1
        seen.add(tr)
    print(W, len(seen), round(math.log2(len(seen)), 3), 2 * W + 1, flush=True)
