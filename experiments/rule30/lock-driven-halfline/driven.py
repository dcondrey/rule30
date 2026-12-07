"""0-initial right half-line driven by a prescribed centre column.

Rule 30: x_i(t+1) = x_{i-1}(t) XOR (x_i(t) OR x_{i+1}(t)).
The half-line i >= 1 needs only x_0 as a left boundary, so with the lone
seed's own initial data (x_i(0)=0 for i>=1) the whole right half-plane is a
deterministic function of the centre column c = x_0.  No fiber, no free
boundary.

State packing: integer R with bit j = x_{j+1}.
    left  = (R << 1) | c      bit j = x_j          (j=0 -> the drive)
    mid   = R                 bit j = x_{j+1}
    right = R >> 1            bit j = x_{j+2}
"""

from __future__ import annotations


def run_halfline(drive, T: int, rule: int = 30, ncols: int = 3,
                 init: int = 0) -> list[list[int]]:
    """drive: callable t -> bit, for t = 0..T-1.  Returns cols[k][t] = x_{k+1}(t)."""
    R = init
    mask = (1 << (T + 2)) - 1
    out = [[] for _ in range(ncols)]
    for t in range(T):
        for k in range(ncols):
            out[k].append((R >> k) & 1)
        c = drive(t) & 1
        left = ((R << 1) | c) & mask
        if rule == 30:
            R = (left ^ (R | (R >> 1))) & mask
        elif rule == 90:
            R = (left ^ (R >> 1)) & mask
        else:
            raise ValueError(rule)
    return out


def lone_seed_cols(T: int, rule: int = 30, ncols: int = 4) -> list[list[int]]:
    """True lone-seed diagram, cols[k][t] = s(t, k) for k = 0..ncols-1."""
    mask = (1 << (2 * T + 8)) - 1
    mid = T + 4
    row = 1 << mid
    out = [[] for _ in range(ncols)]
    for _ in range(T):
        for k in range(ncols):
            out[k].append((row >> (mid + k)) & 1)
        left = (row << 1) & mask
        right = row >> 1
        if rule == 30:
            row = (left ^ (row | right)) & mask
        else:
            row = (left ^ right) & mask
    return out


def _pack(seq) -> tuple[int, int]:
    v = 0
    for i, b in enumerate(seq):
        if b:
            v |= 1 << i
    return v, len(seq)


def min_eventual_period(seq, qmax: int, drop_frac: float = 0.2,
                        min_reps: int = 10):
    """Smallest q <= qmax with seq[i] == seq[i+q] on the tail, requiring the
    tail to hold at least min_reps full repetitions.  None if not found.

    Bit-parallel: the tail is one big integer, and q-periodicity is
    (v ^ (v >> q)) & overlap_mask == 0.
    """
    n = len(seq)
    d = int(n * drop_frac)
    tail = seq[d:]
    m = len(tail)
    v, _ = _pack(tail)
    for q in range(1, qmax + 1):
        if m < min_reps * q:
            break
        overlap = (1 << (m - q)) - 1
        if ((v ^ (v >> q)) & overlap) == 0:
            return q
    return None


def necklaces(p: int):
    """Primitive binary necklaces of length p, nonconstant, one per rotation."""
    seen = set()
    out = []
    for m in range(1 << p):
        w = tuple((m >> i) & 1 for i in range(p))
        if all(x == w[0] for x in w):
            continue
        if any(all(w[i] == w[(i + d) % p] for i in range(p))
               for d in range(1, p) if p % d == 0):
            continue                                   # imprimitive
        rots = min(tuple(w[(i + r) % p] for i in range(p)) for r in range(p))
        if rots in seen:
            continue
        seen.add(rots)
        out.append(rots)
    return out
