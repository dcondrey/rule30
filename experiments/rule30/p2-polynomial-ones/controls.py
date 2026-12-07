"""Controls for Theorem A's chain: Rule 90, 150, 210 (and Rule 30 as reference) singletons.

For each rule: centre column to N, ones count, longest zero run, and the zero-centre horizon
of finite rows of radius w (exhaustive, w <= 8, horizon capped at CAP): if some nonzero row
holds a zero centre for CAP steps, the analogue of thm:horizon fails for that rule.
"""
import sys

N = int(sys.argv[1]) if len(sys.argv) > 1 else 4096
CAP = 120


def step(rule, x, width_mask):
    a = x << 1  # bit p holds x[p-1]
    c = x >> 1  # bit p holds x[p+1]
    out = 0
    for nb in range(8):
        if (rule >> nb) & 1:
            l, m, r = (nb >> 2) & 1, (nb >> 1) & 1, nb & 1
            t = (a if l else ~a) & (x if m else ~x) & (c if r else ~c)
            out |= t
    return out & width_mask


def centre(rule, x0, off, steps):
    mask = (1 << (2 * off + 1)) - 1
    x, col = x0, []
    for _ in range(steps + 1):
        col.append((x >> off) & 1)
        x = step(rule, x, mask)
    return col


def longest_zero_run(col):
    best = run = 0
    for v in col:
        run = run + 1 if v == 0 else 0
        best = max(best, run)
    return best


for rule in (30, 90, 150, 210):
    off = N + 2
    col = centre(rule, 1 << off, off, N)
    ones = sum(col)
    last1 = max(t for t, v in enumerate(col) if v)
    lperm = all(((rule >> (nb | 4)) & 1) != ((rule >> (nb & 3)) & 1) for nb in range(4))
    print(f"rule {rule}: left-permutive={lperm} N={N} ones={ones} last one at t={last1} "
          f"longest zero run={longest_zero_run(col)} first 24={''.join(map(str, col[:24]))}")
    # exhaustive zero-centre horizon for radius w
    hz = []
    for w in range(1, 8):
        o = w + CAP + 2
        best = -1
        for y in range(1, 1 << (2 * w + 1)):
            if (y >> w) & 1:
                continue  # x_0 = 0
            col_w = centre(rule, y << (o - w), o, CAP)
            h = 0
            while h <= CAP and col_w[h] == 0:
                h += 1
            best = max(best, h - 1)
        hz.append(best)
    print(f"rule {rule}: max zero-centre horizon for w=1..7 (cap {CAP}): {hz}", flush=True)
