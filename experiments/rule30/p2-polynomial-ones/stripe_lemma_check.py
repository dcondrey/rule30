"""Checks for the stripe-persistence lemma and its light-cone consequence (Rule 30).

Lemma S: if F(x) is alternating on [a, e] then x is alternating on [a-1, e-4].
Part 1 checks it exhaustively on all words x of length n (n given), every maximal and
every non-maximal alternating window of F(x).
Corollary C (singleton): an alternating block of row T whose left end lies at distance
d = a + T from the left cone edge has length k <= 1 + 3*ceil((d+2)/2).
Part 2 scans every alternating block (maximal runs) of every singleton row T <= TMAX and
reports the largest k - bound(d), plus the same for Rule 90 as a control (expected to fail).
"""
import sys

n, TMAX = int(sys.argv[1]), int(sys.argv[2])


def F30(x):
    return [x[i - 1] ^ (x[i] | x[i + 1]) for i in range(1, len(x) - 1)]


def alt(w):
    return all(w[i] != w[i + 1] for i in range(len(w) - 1))


bad = checked = 0
for v in range(1 << n):
    x = [(v >> i) & 1 for i in range(n)]
    y = F30(x)  # y[j] is the cell above x[j+1]
    m = len(y)
    for a in range(m):
        e = a
        while e + 1 < m and y[e + 1] != y[e]:
            e += 1
            # window y[a..e] alternating; claim x alternating on positions (a+1)-1 .. (e+1)-4
            lo, hi = a, e - 3
            if hi - lo >= 1:
                checked += 1
                if not alt(x[lo:hi + 1]):
                    bad += 1
print(f"Lemma S exhaustive over all {1 << n} words of length {n}: {checked} windows, {bad} failures")


def bound(d):
    return 1 + 3 * ((d + 2 + 1) // 2)


for rule in (30, 90):
    off = TMAX + 2
    x = 1 << off
    mask = (1 << (2 * off + 1)) - 1
    worst = None
    viol = 0
    for T in range(TMAX + 1):
        if T >= 2:
            s = bin(x)[2:].zfill(2 * off + 1)[::-1]  # s[p] = cell p - off
            row = s[off - T: off + T + 1]
            i = 0
            while i < len(row):
                j = i
                while j + 1 < len(row) and row[j + 1] != row[j]:
                    j += 1
                k, d = j - i + 1, i  # left end at position -T + i
                if k >= 2:
                    diff = k - bound(d)
                    if worst is None or diff > worst[0]:
                        worst = (diff, T, d, k)
                    if diff > 0:
                        viol += 1
                i = j + 1
        if rule == 30:
            x = ((x << 1) ^ (x | (x >> 1))) & mask
        else:
            x = ((x << 1) ^ (x >> 1)) & mask
    print(f"rule {rule}: rows T<={TMAX}: blocks violating k <= 1+3*ceil((d+2)/2): {viol}; "
          f"max k-bound(d)={worst[0]} at T={worst[1]} d={worst[2]} k={worst[3]}", flush=True)
