"""Independent numpy (unpacked uint8) recomputation of the K=14 window counts
at sites 0 and -64 for the Rule 30 singleton, t < 2^16, compared with the C
dump. usage: check_rows.py COUNTS_DIR"""
import sys, numpy as np
K, T = 14, 1 << 16
d = sys.argv[1]
W = T + 64
x = np.zeros(2 * W + 1, np.uint8); x[W] = 1
sites = [0, -64]
cnt = np.zeros((2, 1 << K), np.int64)
pw = (1 << np.arange(K)).astype(np.int64)
for t in range(T):
    for k, a in enumerate(sites):
        cnt[k, int((x[W + a:W + a + K].astype(np.int64) * pw).sum())] += 1
    lo, hi = W - t - 2, W + t + 3
    s = x[lo - 1:hi + 1]
    x[lo:hi] = s[:-2] ^ (s[1:-1] | s[2:])
c = np.fromfile(f"{d}/r30_T{T}.bin", np.uint32).reshape(-1, 1 << K)[:2]
print("match sites 0,-64 at T=2^16:", bool((c == cnt).all()))
print("centre ones at T=2^16:", int(sum(cnt[0][w] for w in range(1 << K) if w & 1)))
