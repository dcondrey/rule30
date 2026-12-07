"""Right driven half-line RHP(R, c) for Rule 30 and its speed-one siblings.

Rule 30  x' = p XOR (q OR r)
Rule 90  x' = p XOR r
Rule 210 x' = p XOR (NOT q AND r)

The half-line i >= 1 needs only x_0 as its left neighbour, so with the boundary
column c imposed and initial data R on i >= 1 the whole right half-plane is a
deterministic function of (R, c).

State packing: integer R with bit j = x_{j+1}.
    left  = (R << 1) | c      bit j = x_j          (j = 0 -> the drive)
    mid   = R                 bit j = x_{j+1}
    right = R >> 1            bit j = x_{j+2}
"""

from __future__ import annotations

RULES = (30, 90, 210)


def step(R: int, c: int, rule: int, mask: int) -> int:
    left = ((R << 1) | (c & 1)) & mask
    if rule == 30:
        return (left ^ (R | (R >> 1))) & mask
    if rule == 90:
        return (left ^ (R >> 1)) & mask
    if rule == 210:
        return (left ^ (~R & (R >> 1))) & mask
    raise ValueError(rule)


def run_halfline(drive, T: int, rule: int = 30, ncols: int = 1,
                 init: int = 0) -> list[list[int]]:
    """drive: callable t -> bit for t = 0..T-1.  Returns cols[k][t] = x_{k+1}(t)."""
    R = init
    mask = (1 << (T + 2)) - 1
    out = [[] for _ in range(ncols)]
    for t in range(T):
        for k in range(ncols):
            out[k].append((R >> k) & 1)
        R = step(R, drive(t), rule, mask)
    return out


def run_halfline_pair(drive, T: int, rule: int, init: int):
    """Column-1 traces of RHP(init, c) and RHP(empty, c), plus the leftmost
    differing column at each time (None when the two rows agree)."""
    mask = (1 << (T + 2)) - 1
    A, B = init, 0
    a, b, lead = [], [], []
    for t in range(T):
        a.append(A & 1)
        b.append(B & 1)
        d = A ^ B
        lead.append(None if d == 0 else (d & -d).bit_length())  # column index
        c = drive(t)
        A = step(A, c, rule, mask)
        B = step(B, c, rule, mask)
    return a, b, lead


def lone_seed_cols(T: int, rule: int = 30, ncols: int = 4) -> list[list[int]]:
    """True singleton diagram on the full line, cols[k][t] = s(t, k)."""
    mask = (1 << (2 * T + 8)) - 1
    mid = T + 4
    row = 1 << mid
    out = [[] for _ in range(ncols)]
    for _ in range(T):
        for k in range(ncols):
            out[k].append((row >> (mid + k)) & 1)
        left = (row << 1) & mask
        if rule == 30:
            row = (left ^ (row | (row >> 1))) & mask
        elif rule == 90:
            row = (left ^ (row >> 1)) & mask
        elif rule == 210:
            row = (left ^ (~row & (row >> 1))) & mask
        else:
            raise ValueError(rule)
    return out


def pack(seq) -> int:
    v = 0
    for i, b in enumerate(seq):
        if b:
            v |= 1 << i
    return v


def min_eventual_period(seq, qmax: int, drop_frac: float = 0.2,
                        min_reps: int = 10):
    """Smallest q <= qmax with seq q-periodic on the tail after dropping
    drop_frac, requiring the tail to span min_reps full repetitions.
    None means "no period <= qmax at this length", never "aperiodic"."""
    n = len(seq)
    tail = seq[int(n * drop_frac):]
    m = len(tail)
    v = pack(tail)
    for q in range(1, qmax + 1):
        if m < min_reps * q:
            break
        overlap = (1 << (m - q)) - 1
        if ((v ^ (v >> q)) & overlap) == 0:
            return q
    return None


def necklaces(p: int):
    """Primitive nonconstant binary necklaces of length p, one per rotation."""
    seen, out = set(), []
    for m in range(1 << p):
        w = tuple((m >> i) & 1 for i in range(p))
        if all(x == w[0] for x in w):
            continue
        if any(all(w[i] == w[(i + d) % p] for i in range(p))
               for d in range(1, p) if p % d == 0):
            continue
        rot = min(tuple(w[(i + r) % p] for i in range(p)) for r in range(p))
        if rot in seen:
            continue
        seen.add(rot)
        out.append(rot)
    return out


def phases(w):
    p = len(w)
    return [tuple(w[(i + ph) % p] for i in range(p)) for ph in range(p)]
