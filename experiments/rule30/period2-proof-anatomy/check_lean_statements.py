"""Numerical check of the statements of Rule30Period2Anatomy.lean, in that file's own indexing.

ev(t, x) is a two-sided Rule 30 evolution, f(a, b, d) = a XOR (b OR d) with a the left neighbour.
The centre alternates as c(t) = (t + fph) mod 2, so the zero-times are t = 2 s + fph and h(s) = ev(2 s + fph, 1).

1. excess_bound_at_01. Finite configurations with leftmost one at -W (W >= 1), centre alternating on [0, H].
   For every sigma, Q >= 1 and the largest n with h(sigma + i + Q) = h(sigma + i) for i + Q < n and
   2 (sigma + n) + fph <= H, check n <= 2 Q + sigma + (W + fph - 1) // 2.
2. no_eleven, no_five_zeros. Driven right half-line hl with drive c(u) = u mod 2 (zero-time 0), every
   right row: h(s) = 1 forces h(s + 1) = 0, and h(0..4) are never all 0. Also that 1 0 0 0 0 occurs.
3. delta_update and its table, for all Booleans.
4. Rule 90 (g(a, b, d) = a XOR d): column -1 of the driven left half-plane is linear in (y, c), and has
   no period q <= 16 on a late window for random finite y and periodic c with a one.
"""
import itertools
import random
import sys


def out(line):
    sys.stdout.write(line + "\n")


f = lambda a, b, d: a ^ (b | d)
g = lambda a, b, d: a ^ d


def evolve(cells, steps):
    """cells: dict x -> bit at time 0, finite support. Returns rows[t][x] for |x| <= span."""
    span = max(abs(x) for x in cells) + steps + 2
    row = {x: cells.get(x, 0) for x in range(-span, span + 1)}
    rows = [row]
    for _ in range(steps):
        row = {x: f(row.get(x - 1, 0), row[x], row.get(x + 1, 0)) for x in row}
        rows.append(row)
    return rows


# 1. excess bound on genuine finite configurations
cases = viol = tight = 0
for W in range(1, 7):
    for left in itertools.product((0, 1), repeat=W - 1):
        y = {-k: b for k, b in zip(range(1, W), left)}
        y[-W] = 1
        for R in range(0, 10):
            for right in itertools.product((0, 1), repeat=R):
                for x0 in (0, 1):
                    fph = x0
                    cells = dict(y)
                    cells[0] = x0
                    cells.update({k: b for k, b in zip(range(1, R + 1), right)})
                    steps = 40
                    rows = evolve(cells, steps)
                    H = 0
                    while H + 1 <= steps and rows[H + 1][0] == (H + 1 + fph) % 2:
                        H += 1
                    assert rows[0][0] == fph % 2
                    smax = (H - fph) // 2
                    h = [rows[2 * s + fph][1] for s in range(smax + 1)]
                    for sigma in range(len(h)):
                        for Q in range(1, len(h)):
                            n = Q
                            while 2 * (sigma + n + 1) + fph <= H and sigma + n < len(h) and h[sigma + n] == h[sigma + n - Q]:
                                n += 1
                            # n is the largest length with period Q inside the horizon
                            if 2 * (sigma + n) + fph > H:
                                continue
                            cases += 1
                            bound = 2 * Q + sigma + (W + fph - 1) // 2
                            viol += n > bound
                            tight += n == bound
out(f"excess bound: {cases} factor cases on finite configurations, violations {viol}, attained {tight}")
assert viol == 0


# 2. driven right half-line at the alternating drive
def hl_trace(R, samples):
    """Rule 30 on cells 1..len(R) with cell 0 driven by u mod 2; returns x_1 at the zero-times 0, 2, 4, ..."""
    row = list(R) + [0] * (2 * samples + 4)
    out = []
    for u in range(2 * samples + 1):
        if u % 2 == 0:
            out.append(row[0])
        c = u % 2
        row = [f(c if i == 0 else row[i - 1], row[i], row[i + 1] if i + 1 < len(row) else 0) for i in range(len(row))]
    return out


seen_10000 = False
for R in itertools.product((0, 1), repeat=12):
    h = hl_trace(R, 5)
    for s in range(5):
        assert not (h[s] == 1 and h[s + 1] == 1), R
    assert any(h[0:5]), R
    seen_10000 |= h[0:5] == [1, 0, 0, 0, 0]
rng = random.Random(20261206)
for _ in range(400):
    R = [rng.randint(0, 1) for _ in range(120)]
    h = hl_trace(R, 50)
    assert all(not (h[s] and h[s + 1]) for s in range(50))
    assert all(any(h[s:s + 5]) for s in range(46))
out(f"right half-line: no 11 and no 00000 on all 4096 rows of length 12 and 400 random rows; 10000 occurs: {seen_10000}")
assert seen_10000

# 3. lag-two defect update
B = lambda a, b, dx, dy: (a | b) ^ ((a ^ dx) | (b ^ dy))
for p, a, b, p2, a2, b2 in itertools.product((0, 1), repeat=6):
    lhs = f(p, a, b) ^ f(p2, a2, b2)
    assert lhs == (p ^ p2) ^ B(a, b, a ^ a2, b ^ b2)
for a, b, dx, dy in itertools.product((0, 1), repeat=4):
    v = B(a, b, dx, dy)
    if (a, b) == (0, 0):
        assert v == dx | dy
    elif (a, b) == (0, 1):
        assert v == (1 - dx) & dy
    elif dx == 0:
        assert v == 0
    else:
        assert v == 1 - (b ^ dy)
out("delta update and table: all 64 + 16 assignments agree")


# 4. Rule 90 driven left half-plane, same indexing as lhp
def column1(rule, y, c, tmax):
    width = len(y) + tmax + 3
    row = [c(0)] + [y[j] if j < len(y) else 0 for j in range(1, width)]
    out = []
    for t in range(tmax + 1):
        out.append(row[1])
        row = [c(t + 1)] + [rule(row[j + 1], row[j], row[j - 1]) for j in range(1, width - 1)] + [0]
    return out


for _ in range(200):
    W = rng.randint(1, 8)
    y1 = [0] + [rng.randint(0, 1) for _ in range(W)]
    y2 = [0] + [rng.randint(0, 1) for _ in range(W)]
    P = rng.randint(1, 4)
    p1 = [rng.randint(0, 1) for _ in range(P)]
    p2 = [rng.randint(0, 1) for _ in range(P)]
    c1 = lambda t, p=p1, P=P: p[t % P]
    c2 = lambda t, p=p2, P=P: p[t % P]
    a = column1(g, y1, c1, 300)
    b = column1(g, y2, c2, 300)
    s = column1(g, [u ^ v for u, v in zip(y1, y2)], lambda t: c1(t) ^ c2(t), 300)
    assert s == [u ^ v for u, v in zip(a, b)]
    if any(y1) or any(p1):
        for q in range(1, 17):
            assert any(a[t + q] != a[t] for t in range(150, 300 - q)), (y1, p1, q)
out("Rule 90: column -1 linear in (y, c) and without period <= 16 on [150, 300) in 200 random cases")
