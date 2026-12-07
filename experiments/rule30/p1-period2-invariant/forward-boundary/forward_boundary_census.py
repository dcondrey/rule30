"""Forward formulation of the period-two left obligation.
Rule 30 on the half-line i <= -1, boundary column s(t,0) = t mod 2, finite initial word u of width w
(u occupies positions -w..-1, leftmost cell 1).  Condition (L1): s(2k,-2) != s(2k,-1) for every k
(equivalently column -1 is 1 at every odd time).  Census: number of even steps each word survives,
the survivor profile N_w(k), and the maximum M(w).  Vectorised over all 2^(w-1) words."""
import sys
import numpy as np
W_MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 18
for w in range(2, W_MAX + 1):
    N = 1 << (w - 1)
    idx = np.arange(N, dtype=np.uint32)
    # row at time 0: positions -w..-1 as columns 0..w-1 ; leftmost (col 0) = 1
    row = np.zeros((N, w), dtype=np.uint8)
    row[:, 0] = 1
    for b in range(w - 1):
        row[:, w - 1 - b] = (idx >> b) & 1
    alive = np.ones(N, dtype=bool)
    survived = np.zeros(N, dtype=np.int32)   # even steps survived
    profile = []
    t = 0
    while alive.any() and t <= 4 * w + 40:
        if t % 2 == 0:
            L = row.shape[1]
            fail = alive & (row[:, L - 2] == row[:, L - 1])
            survived[alive & ~fail] += 1
            alive &= ~fail
            profile.append(int(alive.sum()))
            if not alive.any():
                break
        # step: new width L+1 (pattern grows left by one); positions -(L+1)..-1
        c_t = t % 2
        L = row.shape[1]
        ext = np.zeros((N, L + 2), dtype=np.uint8)      # cols: -(L+1) .. 0  (last col = boundary)
        ext[:, 1:L + 1] = row
        ext[:, L + 1] = c_t
        left = ext[:, 0:L]        # s(t, i-1) for i = -(L)..-1  -> new positions -(L+1)?? handle by shifting
        # new cell at position p (col index q in the new frame of width L+1, q=0 is -(L+1)):
        # s(t+1,p) = s(t,p-1) XOR (s(t,p) OR s(t,p+1)); in ext, position p has col q+... use ext directly:
        new = np.zeros((N, L + 1), dtype=np.uint8)
        # ext col k corresponds to position -(L+1)+k ; new col q corresponds to position -(L+1)+q
        # s(t,p-1) = ext[:, q-1] (zero for q=0), s(t,p) = ext[:, q], s(t,p+1) = ext[:, q+1]
        prev_left = np.zeros((N, L + 1), dtype=np.uint8); prev_left[:, 1:] = ext[:, 0:L]
        new = prev_left ^ (ext[:, 0:L + 1] | ext[:, 1:L + 2])
        row = new
        t += 1
    M = int(survived.max())
    top = np.nonzero(survived == M)[0]
    word = "".join(str(int(x)) for x in np.concatenate([[1], [(top[0] >> b) & 1 for b in range(w - 2, -1, -1)]]))
    print(f"w={w:2d} words={N:7d} M(w)={M:3d} argmax {word} | survivors after k even steps: {profile[:M + 1]}")
