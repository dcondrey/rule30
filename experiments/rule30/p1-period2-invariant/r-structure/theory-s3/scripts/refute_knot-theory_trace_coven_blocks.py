"""Coven-style aligned two-block subshifts for f(x)_i = x_i ^ (x_(i+1) | x_(i+2)).

See refute_knot-theory_trace_coven_blocks.prereg.md. Bit i of an integer is x_i.
"""
import random
import sys

import numpy as np


# Positive control: Coven's map with the aperiodic block B = 01, x_0 + x_1 (1 + x_2).
CONTROL = "--coven01" in sys.argv


def f_words(w, n):
    """Apply f to every length-n word in array w; result has length n - 2."""
    m = (1 << (n - 2)) - 1
    if CONTROL:
        return (w ^ ((w >> 1) & ~(w >> 2))) & m
    return (w ^ ((w >> 1) | (w >> 2))) & m


def f_seq(x):
    if CONTROL:
        return [x[i] ^ (x[i + 1] & (1 - x[i + 2])) for i in range(len(x) - 2)]
    return [x[i] ^ (x[i + 1] | x[i + 2]) for i in range(len(x) - 2)]


def bits(w, k):
    return [(w >> i) & 1 for i in range(k)]


def verify(A, B, k, p, rng, trials=200, blocks=12):
    for _ in range(trials):
        seq = [rng.choice((A, B)) for _ in range(blocks)]
        x = [b for blk in seq for b in bits(blk, k)]
        y = x
        for _ in range(p):
            y = f_seq(y)
        for j in range(len(y) // k):
            blk = sum(b << i for i, b in enumerate(y[j * k:(j + 1) * k]))
            if blk not in (A, B):
                return False
    return True


def search(k, p):
    n = 2 * k
    w = np.arange(1 << n, dtype=np.uint32)
    for step in range(p):
        w = f_words(w, n - 2 * step)
    psi = (w & ((1 << k) - 1)).reshape(1 << k, 1 << k).T  # psi[C, D], C = low k bits
    hits = []
    for A in range(1 << k):
        row_A = psi[A]
        for B in range(A + 1, 1 << k):
            vals = (row_A[A], row_A[B], psi[B, A], psi[B, B])
            if any(v != A and v != B for v in vals):
                continue
            if vals[0] == vals[1] and vals[2] == vals[3]:
                continue
            hits.append((A, B, vals))
    return hits


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    kmax = int(args[0]) if args else 12
    rng = random.Random(20260919)
    # Control: psi agrees with direct application on random pairs.
    for k, p in ((5, 2), (8, 3)):
        n = 2 * k
        w = np.arange(1 << n, dtype=np.uint32)
        for step in range(p):
            w = f_words(w, n - 2 * step)
        for _ in range(500):
            C, D = rng.randrange(1 << k), rng.randrange(1 << k)
            y = bits(C, k) + bits(D, k)
            for _ in range(p):
                y = f_seq(y)
            direct = sum(b << i for i, b in enumerate(y[:k]))
            assert int(w[C | (D << k)]) & ((1 << k) - 1) == direct, (k, p, C, D)
    print("control: vectorized psi matches direct f^p on 1000 random pairs")
    total = 0
    for k in range(2, kmax + 1):
        for p in range(1, k // 2 + 1):
            hits = search(k, p)
            total += len(hits)
            for A, B, vals in hits:
                shift_only = vals == (A, B, A, B)
                ok = verify(A, B, k, p, rng)
                print(f"HIT k={k} p={p} A={bits(A, k)} B={bits(B, k)} psi(AA,AB,BA,BB)={vals} "
                      f"shift_only={shift_only} verified={ok}")
            print(f"k={k} p={p} hits={len(hits)}", flush=True)
    print(f"total hits {total}")


if __name__ == "__main__":
    main()
