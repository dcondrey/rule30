"""Backward iteration of a vertical-stripe block (01)^n under Rule 30.

A long centre zero run of the singleton at time T is, by the stripe formula, an alternating
word left of the centre in row T. Each length-L word has exactly four length-(L+2) Rule 30
preimages, fixed by the two rightmost cells (left permutivity). This script follows all 4^s
s-step preimages of (01)^n and records how much left-periodic structure survives: for each
preimage word, the longest prefix with period <= PMAX. If structure survived, the light-cone
boundary of the singleton could be played against it; if it collapses, that route is closed.
"""
import sys

n, S, PMAX = int(sys.argv[1]), int(sys.argv[2]), 8


def preimages(y):
    L = len(y)
    out = []
    for r0 in (0, 1):
        for r1 in (0, 1):
            p = [0] * (L + 2)
            p[L], p[L + 1] = r0, r1
            for i in range(L, 0, -1):  # y[i-1] = p[i-1] ^ (p[i] | p[i+1])
                p[i - 1] = y[i - 1] ^ (p[i] | p[i + 1])
            out.append(p)
    return out


def periodic_prefix(w):
    best = (0, 0)
    for per in range(1, PMAX + 1):
        k = per
        while k < len(w) and w[k] == w[k - per]:
            k += 1
        if k > best[0]:
            best = (k, per)
    return best


def image(p):
    return [p[i] ^ (p[i + 1] | p[i + 2]) for i in range(len(p) - 2)]


level = [[(i + 1) % 2 for i in range(2 * n)]]  # (01)^n read left to right
for s in range(1, S + 1):
    prev = level
    level = [p for y in prev for p in preimages(y)]
    assert all(image(level[4 * j + k]) == prev[j] for j in range(min(len(prev), 64)) for k in range(4))
    pp = [periodic_prefix(w) for w in level]
    lens = [a for a, _ in pp]
    pers = sorted({b for a, b in pp if a == max(lens)})
    frac_long = sum(1 for a in lens if a >= len(level[0]) // 2) / len(lens)
    print(f"s={s} words={len(level)} length={len(level[0])} longest periodic prefix (period<={PMAX}): "
          f"max={max(lens)} median={sorted(lens)[len(lens)//2]} min={min(lens)} "
          f"frac>=half={frac_long:.4f} periods at max={pers}", flush=True)
