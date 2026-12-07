"""Fibre-size entropy of the trace map at width 16 (Meier-Staffelbach comparison): with the seed
uniform on {0,1}^16, H(seed | rho_0..rho_(k-1)) = 16 - H(rho prefix), per cell of the seed, for
k = 4..128.  Meier-Staffelbach 1991 report 18.1 bits over 150 guessed cells (0.121 per cell)
for the cyclic n = 300 Rule 30 generator with 150 known centre bits."""
import sys
import numpy as np
sys.path.insert(0, "forward-boundary")
from right_seed_margin import pack, right_traces, unpack
W, N, CH, M = 16, 1 << 16, 8192, 512
r_all = np.empty((M, N // 64), np.uint64)
for c in range(N // CH):
    seeds = np.arange(c * CH, (c + 1) * CH)
    sb = ((seeds[None, :] >> np.arange(W)[:, None]) & 1).astype(np.uint8)
    r_all[:, c * CH // 64:(c + 1) * CH // 64] = right_traces(pack(sb), M)
rho = unpack(r_all[0::2], N).T  # (N, 256)
print("k  distinct  H(rho_<k) bits  H(seed|rho_<k)  per cell (/16)")
for k in (4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 256):
    _, cnt = np.unique(np.packbits(rho[:, :k], axis=1), axis=0, return_counts=True)
    p = cnt / N
    H = float(-(p * np.log2(p)).sum())
    print(f"{k:3d} {len(cnt):8d} {H:10.3f} {16 - H:14.3f} {(16 - H) / 16:12.4f}")
