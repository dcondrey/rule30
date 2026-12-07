"""Left reconstruction at the onset. Right seed y (positions 1..W at time 0), drive w^inf from time 0 (phase fixed
by the onset), cone gives x_1(t); left permutivity gives column -k from columns -k+1, -k+2 as bit-parallel ints:
col_(-k-1) = (col_(-k) >> 1) XOR (col_(-k) OR col_(-k+1)), bit t = value at time t. x_(-k)(0) is bit 0."""
import sys
from cone import step
def left_row(seed_int, drive, K):
    p = len(drive); T = K + 2
    R = (seed_int << 1) | int(drive[0])
    c = 0; x1 = 0
    for t in range(T):
        c |= int(drive[t % p]) << t
        x1 |= ((R >> 1) & 1) << t
        R = step(R, int(drive[(t + 1) % p]))
    cols = [c, x1]  # columns 0, 1 as bit-vectors over t
    prev2, prev1 = x1, c            # columns 1, 0
    L = []
    mask = (1 << T) - 1
    for k in range(1, K + 1):
        new = ((prev1 >> 1) ^ (prev1 | prev2)) & mask   # column -k
        L.append(new & 1)
        prev2, prev1 = prev1, new
    return L
if __name__ == '__main__':
    K = int(sys.argv[1])
    L = left_row(0, '01', K)
    ones = sum(L)
    runs = []; r = 0
    for v in L:
        if v == 0: r += 1
        else:
            if r: runs.append(r)
            r = 0
    print(f"empty seed, drive 01: left row x_(-k)(0), k=1..{K}: ones {ones} (density {ones/K:.4f}); last 1 at k={K - L[::-1].index(1)};"
          f" longest zero run {max(runs)}; first 80: {''.join(map(str, L[:80]))}")
    # actual onsets: first k > T with x_(-k)(T) = 1 under the phase-matched drive from the actual right half
    Tmax = int(sys.argv[2]); R = 1 << Tmax; rows = []
    for t in range(Tmax + 1):
        rows.append(R); R = (R << 1) ^ (R | (R >> 1))
    depths = []
    for T in range(1, Tmax + 1):
        row = rows[T]; c = (row >> Tmax) & 1
        y = sum(((row >> (Tmax + i)) & 1) << (i - 1) for i in range(1, T + 1))
        drive = '01' if c == 0 else '10'
        Lr = left_row(y, drive, T + 400)
        # sanity: the reconstruction must reproduce the actual left half at time T for k <= T, since c(T) and x_1 cone
        # agree with the orbit only at time T itself; so only compare position -T..-1 at time T? No: the cone's x_1
        # diverges from the orbit after time T, so the reconstruction is a hypothetical left half; report first 1 beyond T.
        k = next((k for k in range(T + 1, T + 401) if Lr[k - 1] == 1), None)
        depths.append((T, drive, None if k is None else k - T))
    print("onset T -> depth (k - T) of the first reconstructed 1 beyond the support, T=1..%d:" % Tmax)
    print(' '.join(f"{T}:{d}" for T, _, d in depths))
    ds = [d for _, _, d in depths if d is not None]
    print(f"all refuted: {all(d is not None for _,_,d in depths)}; max depth {max(ds)}; mean {sum(ds)/len(ds):.2f}")
