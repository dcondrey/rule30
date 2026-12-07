"""The 0001-driven cone fed by periodic light-cone strip data, bit-sliced over all strip pairs.

Finiteness, made exact.  For a finite right seed of width W, the cell x_i(t)
with i <= t (inside the wall's light cone) is determined by the drive and by
the two sequences A(t) = x_(t+1)(t), B(t) = x_(t+2)(t) read along the cone's
boundary lines; the cell x_(t+1)(t+1) = x_t(t) XOR (A(t) OR B(t)) and the
cell x_t(t+1) reads A(t) directly.  For a finite seed, A and B are the free
evolution's right diagonals at distances W-1 and W-2 from the right edge,
which are purely periodic from time 0 with periods dividing 2^(W-1) and
2^(W-2) (d_0 = 1, d_1 and d_2 alternate, d_k(t+1) = d_k(t) XOR
(d_(k-1)(t) OR d_(k-2)(t))).  So a finite seed enters the wall dynamics only
through a periodic strip pair, and the open lemma "finitely many events"
would follow from: every periodic strip pair of period 2^j gives finitely
many events.  This script drives the cone with every strip pair of period
P (A and B each a P-bit word, 2^(2P) pairs at once, bit-sliced) and records
the last event block (prefix 0111 at a block time) per pair.

Run:  uv run --no-project python strip_cone.py [P] [BLOCKS]
"""
import sys
import numpy as np

P = int(sys.argv[1]) if len(sys.argv) > 1 else 8
BLOCKS = int(sys.argv[2]) if len(sys.argv) > 2 else 300
drive = [0, 0, 0, 1]
NV = 2 * P                      # variables: A_0..A_(P-1), B_0..B_(P-1)
n = 1 << NV
full = (1 << n) - 1


def varmask(j):
    block = ((1 << (1 << j)) - 1) << (1 << j)
    m, size = block, 1 << (j + 1)
    while size < n:
        m |= m << size
        size <<= 1
    return m


A = [varmask(j) for j in range(P)]
B = [varmask(P + j) for j in range(P)]
cells = [A[0], B[0]]            # time 0: cell 1 = A(0), cell 2 = B(0); nothing inside yet
last_event = np.full(n, -1, dtype=np.int64)
n_events = np.zeros(n, dtype=np.int64)


def to_bool(x):
    b = x.to_bytes((n + 7) // 8, "little")
    return np.unpackbits(np.frombuffer(b, dtype=np.uint8), bitorder="little")[:n].astype(bool)


T = 4 * BLOCKS
for t in range(1, T + 1):
    b = full if drive[(t - 1) % 4] else 0
    # cells at time t-1: indices 0..t  (cell i at index i-1), inside cells 1..t-1 plus A(t-1), B(t-1)
    new = [(b if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]   # cells 1..t
    new.append(A[t % P])        # cell t+1 = A(t)
    new.append(B[t % P])        # cell t+2 = B(t)
    cells = new
    if t % 4 == 0 and t >= 4:
        ev = (full ^ cells[0]) & cells[1] & cells[2] & cells[3]      # prefix 0111
        if ev:
            e = to_bool(ev)
            last_event[e] = t // 4
            n_events[e] += 1

k = t // 4
late = last_event >= k - 40
print(f"P={P}: {n} strip pairs, {BLOCKS} blocks; pairs with an event in the last 40 blocks: {int(late.sum())}; "
      f"max events {int(n_events.max())}; last-event block quantiles (settled pairs): "
      f"{np.quantile(last_event[~late], [0.5, 0.9, 0.99, 1.0]).tolist()}")
if late.any():
    idx = np.flatnonzero(late)[:8]
    for r in idx:
        a = "".join(str((r >> j) & 1) for j in range(P)); bb = "".join(str((r >> (P + j)) & 1) for j in range(P))
        print(f"   A={a} B={bb} events={n_events[r]} last={last_event[r]}")
np.save(f"last_event_P{P}.npy", last_event)
