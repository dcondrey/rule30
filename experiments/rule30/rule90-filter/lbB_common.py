"""Shared helpers for the LOADBEARING-B control replays.

Every rule is p XOR g(q,r) with p the LEFT neighbour, q the cell, r the RIGHT
neighbour. G[rule] is the table g(q,r) indexed by (q,r). Rule 210 is Rule 30 with
the centre-one output complemented: g210(1,r)=0 where g30(1,r)=1, and both have
g(0,r)=r. Equivalently F210 = F30 XOR identity (30 ^ 204 == 210).
"""
G = {
    30: {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 1},
    90: {(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 1},
    150: {(0, 0): 0, (0, 1): 1, (1, 0): 1, (1, 1): 0},
    210: {(0, 0): 0, (0, 1): 1, (1, 0): 0, (1, 1): 0},
}
RULES = (30, 90, 150, 210)


def f(rule, l, c, r):
    return l ^ G[rule][(c, r)]


def step_full(rule, row):
    """row: dict site->bit with finite support; returns next row (finite support)."""
    if not row:
        return {}
    lo, hi = min(row), max(row)
    out = {}
    for x in range(lo - 1, hi + 2):
        v = f(rule, row.get(x - 1, 0), row.get(x, 0), row.get(x + 1, 0))
        if v:
            out[x] = 1
    return out


def step_half(rule, row, c):
    """Driven right half-line. row: list, index i-1 holds site i>=1; c is site 0."""
    n = len(row)
    out = [0] * (n + 1)
    for i in range(n + 1):
        l = c if i == 0 else row[i - 1]
        q = row[i] if i < n else 0
        r = row[i + 1] if i + 1 < n else 0
        out[i] = l ^ G[rule][(q, r)]
    while out and out[-1] == 0:
        out.pop()
    return out


def half_int_step(rule, row, c, mask):
    """Packed driven half-line: bit i-1 of `row` holds site i. `mask` limits width."""
    g = G[rule]
    # compute g(q,r) bitwise for the four cases
    q = row
    r = row >> 1
    gq = 0
    if g[(0, 1)]:
        gq ^= (~q) & r
    if g[(1, 0)]:
        gq ^= q & (~r)
    if g[(1, 1)]:
        gq ^= q & r
    if g[(0, 0)]:
        gq ^= (~q) & (~r)
    left = (row << 1) | c
    return (left ^ gq) & mask


def inverse_pair(rule, y, b, c):
    """Left-permutive inverse: given output y at site i and input pair (x_i,x_{i+1})=(b,c),
    return (x_{i-1}, x_i)."""
    return (y ^ G[rule][(b, c)], b)


def eventual_period(seq, maxp, min_reps=4):
    """Least p with seq eventually p-periodic (checked on the last max(4p, len/2) terms)."""
    n = len(seq)
    for p in range(1, maxp + 1):
        span = max(min_reps * p, n // 2)
        start = max(0, n - span)
        if all(seq[t] == seq[t + p] for t in range(start, n - p)):
            return p
    return None
