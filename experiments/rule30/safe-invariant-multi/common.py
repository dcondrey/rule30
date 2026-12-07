"""Shared definitions for the multi-attractor safe-invariant certificates (drives 0011, 0001).

Prefix u at a block boundary t = 4k: bit j-1 = x_j(4k). x_1(4k+ph) is bit 0 of the row after
ph driven updates. The zero-phase pattern of u is the integer sum_i x_1(4k + Z[i]) << i.
"""
WORDS = {"0011": (0, 0, 1, 1), "0001": (0, 0, 0, 1)}
ZERO = {w: tuple(i for i, c in enumerate(d) if c == 0) for w, d in WORDS.items()}


def step(row, c, nbits):
    return (((row << 1) | c) ^ (row | (row >> 1))) & ((1 << nbits) - 1)


def block(u, z, L, drive):
    """One block on cells 1..L+4 (exterior z = cells L+1..L+4); returns (L-prefix, pattern bits by phase)."""
    row = u | (z << L); x1 = []
    for c in drive:
        x1.append(row & 1)
        row = step(row, c, L + 4)
    return row & ((1 << L) - 1), x1


def pattern_of(x1, zero):
    return sum(x1[ph] << i for i, ph in enumerate(zero))


def trajectory_x1(R, drive, T):
    """Exact x_1(t) for t in [0, T) from right seed R (bit j-1 = x_j(0)); also block-boundary rows."""
    row = R; x1 = []; rows = []
    for t in range(T):
        if t % 4 == 0: rows.append(row)
        x1.append(row & 1)
        row = step(row, drive[t % 4], R.bit_length() + t + 3)
    return x1, rows


def eventual_pattern(x1, zero, lo, hi):
    """Pattern if x_1 at each zero phase is constant over block times in [lo, hi), else None."""
    vals = []
    for ph in zero:
        s = {x1[t] for t in range(lo, hi) if t % 4 == ph}
        if len(s) != 1: return None
        vals.append(s.pop())
    return sum(b << i for i, b in enumerate(vals))
