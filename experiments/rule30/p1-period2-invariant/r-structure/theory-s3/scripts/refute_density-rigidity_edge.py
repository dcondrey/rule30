"""Exhaustive check of Lemma E (settled left-edge frame from t >= 12) on the zero-wall half-line.

All seeds of width 1..WMAX (leftmost 1 at cell -w), simulated TMAX steps with the wall s(t,0)=0.
For each seed: the earliest t0 such that for every t in [t0, TMAX]
  (D_0..D_10)(t) = (1,1,0,c,1,c,c,0,d,1,c^d), c = D_3(t), d = D_8(t), all cells beyond D_0 zero,
  c(t+1) = 1 - c(t), d(t+1) = c(t) XOR d(t)   (t+1 <= TMAX).
Lemma E claims t0 <= 12 for every seed. Also reports the settle times of D_9 = 1 and of the
D_10 identity, which the derivation puts at 11 and 12.
Usage: uv run --no-project --with numpy python refute_density-rigidity_edge.py [WMAX] [TMAX]
"""
import sys
import numpy as np

WMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 16
TMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 40


def run(seeds, w, tsteps):
    """seeds: (n, w) uint8, seeds[:, j] = s(0,-(j+1)). Returns rows[t][:, i] with i <-> cell -(width-i)."""
    n = len(seeds)
    width = w + tsteps + 12
    row = np.zeros((n, width + 1), np.uint8)   # last index = wall cell 0
    row[:, width - w:width] = seeds[:, ::-1]
    rows = [row]
    for _ in range(tsteps):
        left = np.concatenate([np.zeros((n, 1), np.uint8), row[:, :-1]], axis=1)
        right = np.concatenate([row[:, 1:], np.zeros((n, 1), np.uint8)], axis=1)
        nxt = left ^ (row | right)
        nxt[:, -1] = 0
        row = nxt
        rows.append(row)
    return rows, width


worst_t0 = 0
worst = None
worst_d9 = 0
worst_d10 = 0
total = 0
for w in range(1, WMAX + 1):
    n = 1 << (w - 1)
    seeds = np.zeros((n, w), np.uint8)
    ar = np.arange(n)
    for j in range(w - 1):
        seeds[:, j] = (ar >> j) & 1
    seeds[:, w - 1] = 1
    rows, width = run(seeds, w, TMAX)
    D = np.zeros((TMAX + 1, n, 11), np.uint8)
    beyond = np.zeros((TMAX + 1, n), np.int64)
    physical = np.zeros(TMAX + 1, bool)          # frame cells -(w+t)..-(w+t-10) all on the half-line
    for t in range(TMAX + 1):
        edge = width - (w + t)
        padded = np.concatenate([rows[t], np.zeros((n, 12), np.uint8)], axis=1)
        D[t] = padded[:, edge:edge + 11]
        beyond[t] = rows[t][:, :edge].sum(axis=1)
        physical[t] = (w + t - 10) >= 1
    c = D[:, :, 3]
    d = D[:, :, 8]
    frame = np.stack([np.ones_like(c), np.ones_like(c), np.zeros_like(c), c, np.ones_like(c), c, c,
                      np.zeros_like(c), d, np.ones_like(c), c ^ d], axis=2)
    ok = np.all(D == frame, axis=2) & (beyond == 0)                      # (TMAX+1, n)
    alt = np.ones_like(ok)
    alt[:-1] &= (c[1:] == 1 - c[:-1]) & (d[1:] == (c[:-1] ^ d[:-1]))
    good = ok & alt & physical[:, None]
    # earliest t0 with good[t] for all t >= t0
    suffix = np.ones(n, bool)
    t0 = np.full(n, TMAX + 1, np.int64)
    for t in range(TMAX, -1, -1):
        suffix &= good[t]
        t0[suffix] = t
    d9_settle = np.full(n, TMAX + 1, np.int64)
    s9 = np.ones(n, bool)
    d10_settle = np.full(n, TMAX + 1, np.int64)
    s10 = np.ones(n, bool)
    for t in range(TMAX, -1, -1):
        s9 &= D[t][:, 9] == 1
        d9_settle[s9] = t
        s10 &= D[t][:, 10] == (D[t][:, 8] ^ D[t][:, 3])
        d10_settle[s10] = t
    total += n
    m = int(t0.max())
    if m > worst_t0:
        worst_t0 = m
        i = int(np.argmax(t0))
        worst = (w, "".join(str(int(x)) for x in seeds[i]))
    worst_d9 = max(worst_d9, int(d9_settle.max()))
    worst_d10 = max(worst_d10, int(d10_settle.max()))
    print(f"w={w:2d} seeds={n:6d} max settle t0={m:2d}  D9=1 from <= {int(d9_settle.max())}  D10=D8^D3 from <= {int(d10_settle.max())}")
print(f"seeds checked: {total}; max frame settle time t0 = {worst_t0} (seed w={worst[0]}, s(0,-1..-w)={worst[1]})")
print(f"D_9 = 1 from at most {worst_d9}; D_10 = D_8 XOR D_3 from at most {worst_d10}")
print("LEMMA_E_HOLDS_FROM_12" if worst_t0 <= 12 else "LEMMA_E_FAILS_AT_12")

# Width-independent closure: D_d(t+1) = D_{d-2} XOR (D_{d-1} OR D_d) with D_0 = 1, D_1 = 1 (t >= 1),
# D_2 = 0 (t >= 2) makes (D_3..D_10) autonomous from t = 2. All 256 initial states at t = 2.
worst_chain = 0
worst_state = None
for s in range(256):
    Dv = [1, 1, 0] + [(s >> j) & 1 for j in range(8)]
    hist = {2: list(Dv)}
    for t in range(2, TMAX):
        nxt = [1, 1, 0]
        for d in range(3, 11):
            nxt.append(Dv[d - 2] ^ (Dv[d - 1] | Dv[d]))
        Dv = nxt
        hist[t + 1] = list(Dv)
    t0 = TMAX + 1
    for t in range(TMAX, 2, -1):
        c, d = hist[t][3], hist[t][8]
        fr = [1, 1, 0, c, 1, c, c, 0, d, 1, c ^ d]
        okt = hist[t] == fr
        if t + 1 <= TMAX:
            okt &= hist[t + 1][3] == 1 - c and hist[t + 1][8] == (c ^ d)
        if okt:
            t0 = t
        else:
            break
    if t0 > worst_chain:
        worst_chain, worst_state = t0, s
print(f"autonomous chain, all 256 initial states at t=2: frame holds from t0 <= {worst_chain} (worst state {worst_state:08b})")
print("LEMMA_E_ALL_WIDTHS_FROM_12" if worst_chain <= 12 else "LEMMA_E_CHAIN_FAILS_AT_12")
