"""Numerical sanity check for Rule30DrivenLHP.lean, using its exact indexing.

lhp(t, 0) = c(t); lhp(0, j+1) = y(j+1); lhp(t+1, j+1) = f(lhp(t, j+2), lhp(t, j+1), lhp(t, j)).
lhp(t, n) is cell -n at time t; column -1 is lhp(t, 1); y(0) is unused.
Theorem: y finitely supported, c eventually periodic (p >= 1), (N) => column -1 has
no period q >= 1 from any t1.  Here: no q <= QMAX holds on the second half of [0, T).
"""
import random

f = lambda a, b, d: a ^ (b | d)

def column1(y, c, T):
    W = len(y) + T + 3
    row = [c(0)] + [y[j] if j < len(y) else 0 for j in range(1, W)]
    out = []
    for t in range(T):
        out.append(row[1])
        new = [c(t + 1)] + [f(row[j + 1], row[j], row[j - 1]) for j in range(1, W - 1)] + [0]
        row = new
    return out

def has_period(col, QMAX):
    n = len(col)
    lo = n // 2
    return [q for q in range(1, QMAX + 1) if all(col[t + q] == col[t] for t in range(lo, n - q))]

rng = random.Random(7)
T, QMAX = 1200, 64
bad = 0
ran = 0
for trial in range(60):
    m = rng.randint(0, 6)
    y = [0] + [rng.randint(0, 1) for _ in range(m)]
    pre = [rng.randint(0, 1) for _ in range(rng.randint(0, 5))]
    per = [rng.randint(0, 1) for _ in range(rng.randint(1, 6))]
    c = lambda t, pre=pre, per=per: pre[t] if t < len(pre) else per[(t - len(pre)) % len(per)]
    N = any(y[1:]) or any(c(t) for t in range(len(pre) + len(per)))
    if not N:
        continue
    ran += 1
    if has_period(column1(y, c, T), QMAX):
        bad += 1
print("trials satisfying (N):", ran, "| with a column -1 period q<=64:", bad)
# controls
z = column1([0, 0, 0], lambda t: 0, 200)
print("control y=0,c=0: periods found:", has_period(z, 4)[:3])
one = column1([0], lambda t: 1 if t == 0 else 0, T)
print("c=1 0^omega, y=0: periods found:", has_period(one, QMAX))
