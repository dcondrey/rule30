"""Minimal far-one witness position and delay per prefix under a drive.

For each prefix u (length n), the least m > n such that u 0^inf and
u 0^(m-n-1) 1 0^inf differ in x_1 at some zero time (through 3m+60), with the
first differing zero time t.  Prints the distributions of m - n and t - m, and
the worst cases.

Run:  uv run --no-project python witness_table.py DRIVE [MAXN] [MSPAN]
"""
import itertools
import sys
from collections import Counter

drive = [int(ch) for ch in sys.argv[1]]
MAXN = int(sys.argv[2]) if len(sys.argv) > 2 else 8
MSPAN = int(sys.argv[3]) if len(sys.argv) > 3 else 30
p = len(drive)


def zero_responses(row, T):
    row = list(row) + [0] * (T + 3)
    out = []
    for t in range(T):
        b = drive[t % p]
        if b == 0:
            out.append((t, row[0]))
        row = [(b if i == 0 else row[i - 1]) ^ (row[i] | row[i + 1]) for i in range(len(row) - 1)]
    return out


for n in range(1, MAXN + 1):
    gaps, delays, worst = Counter(), Counter(), []
    for u in itertools.product((0, 1), repeat=n):
        T_base = 3 * (n + MSPAN) + 60
        base = dict(zero_responses(list(u), T_base))
        hit = None
        for m in range(n + 1, n + MSPAN + 1):
            alt = zero_responses(list(u) + [0] * (m - n - 1) + [1], 3 * m + 60)
            diff = [t for t, v in alt if base[t] != v]
            if diff:
                hit = (m, diff[0])
                break
        if hit is None:
            worst.append(("".join(map(str, u)), None))
            continue
        m, t = hit
        gaps[m - n] += 1
        delays[t - m] += 1
        if t - m >= 40:
            worst.append(("".join(map(str, u)), m, t))
    print(f"n={n}: m-n distribution {dict(sorted(gaps.items()))}")
    print(f"      t-m distribution {dict(sorted(delays.items()))}")
    if worst:
        print(f"      slow or missing: {worst[:6]}")
