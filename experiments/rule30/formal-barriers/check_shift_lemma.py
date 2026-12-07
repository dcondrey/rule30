"""Numerical sanity check for Rule30ShiftLemma.lean, using its exact indexing.

hl(c, R, 0) = R; hl(c, R, t+1)[i] = f(c[t] if i == 0 else hl(c,R,t)[i-1], hl[i], hl[i+1]).
Index i is cell i+1; the drive c is column 0.
"""
import itertools
import random

def f(a, b, d):
    return a ^ (b | d)

def hl(c, R, t):
    """Row at time t, as a list valid on indices [0, len(R) - t)."""
    row = list(R)
    for u in range(t):
        row = [f(c(u) if i == 0 else row[i - 1], row[i], row[i + 1]) for i in range(len(row) - 1)]
    return row

def forced_value(c, T):
    """Bit-parallel over all 2^(T+1) rows R[0..T]: return v if hl(c,R,T)[0] == v for all R, else None."""
    n = T + 1
    full = (1 << (1 << n)) - 1
    # cell i as a bitmask over all assignments: bit r set iff R_r[i] = 1
    row = []
    for i in range(n):
        m = 0
        for r in range(1 << n):
            if (r >> i) & 1:
                m |= 1 << r
        row.append(m)
    for u in range(T):
        cu = full if c(u) else 0
        row = [(cu if i == 0 else row[i - 1]) ^ (row[i] | row[i + 1]) for i in range(len(row) - 1)]
    m = row[0]
    return 0 if m == 0 else 1 if m == full else None

rng = random.Random(1)
bad = 0
for _ in range(300):
    W = 30
    R = [rng.randint(0, 1) for _ in range(W)]
    cw = [rng.randint(0, 1) for _ in range(W)]
    c = lambda u: cw[u]
    s, t = rng.randint(0, 10), rng.randint(0, 10)
    lhs = hl(c, R, s + t)
    rhs = hl(lambda u: cw[s + u], hl(c, R, s), t)
    n = min(len(lhs), len(rhs))
    bad += lhs[:n] != rhs[:n]
print("semigroup mismatches (300 random):", bad)

forced = 0
violations = 0
tested = 0
for p in range(1, 7):
    for word in itertools.product([0, 1], repeat=p):
        c = lambda u, w=word: w[u % len(w)]
        for T in range(0, 11):
            v = forced_value(c, T)
            if v is None:
                continue
            forced += 1
            for k in range(1, 4):
                TT = T + k * p
                for _ in range(30):
                    R = [rng.randint(0, 1) for _ in range(TT + 1)]
                    tested += 1
                    violations += hl(c, R, TT)[0] != v
print("forced (c,T,v) instances (p<=6, T<=10):", forced, "shift tests:", tested, "violations:", violations)
# negative control: the lemma's conclusion fails without the forcing hypothesis
c = lambda u: 0
print("control, c=0, T=0 not forced:", forced_value(c, 0))
