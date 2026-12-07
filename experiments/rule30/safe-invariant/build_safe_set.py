"""Greatest zero-phase-safe invariant of L-cell right prefixes for the 0111-driven half-line.

Prefix u: bit j-1 = x_j at a time 4k (drive phase 0, c = 0,1,1,1). A block G is four driven
updates. pi_L(G(x)) depends only on cells 1..L+4, so for each u there are 16 exterior words z.
A_0 = {u : x_1 = 0}; A_(m+1) = {u in A_m : next(u, z) in A_m for every z}. The limit S is closed:
membership at a time 4k gives x_1(4k') = 0 for every k' >= k, for any right tail.
Writes safe_L<L>.npy (bool table over 2^L prefixes) and prints |S| and the iteration count.
"""
import sys, time
import numpy as np

L = int(sys.argv[1]) if len(sys.argv) > 1 else 20
DRIVE = (0, 1, 1, 1)
t0 = time.time()
u = np.arange(1 << L, dtype=np.uint64)
nxt = np.empty((16, 1 << L), dtype=np.uint32)
for z in range(16):
    row = u | (np.uint64(z) << np.uint64(L))
    for c in DRIVE:
        row = ((row << np.uint64(1)) | np.uint64(c)) ^ (row | (row >> np.uint64(1)))
        row &= np.uint64((1 << (L + 4)) - 1)
    nxt[z] = (row & np.uint64((1 << L) - 1)).astype(np.uint32)
alive = (u & np.uint64(1)) == 0
it = 0
while True:
    it += 1
    ok = alive.copy()
    for z in range(16):
        ok &= alive[nxt[z]]
    if (ok == alive).all():
        break
    alive = ok
print(f"L={L} |S|={int(alive.sum())} iterations={it} closure_ok={bool(all(alive[nxt[z][alive]].all() for z in range(16)))} "
      f"prefix6_in_S={bool(alive[6])} seconds={time.time() - t0:.1f}")
np.save(f"safe_L{L}.npy", alive)
