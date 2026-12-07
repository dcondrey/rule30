"""Consistency check for the Rule 90 control: 2-kernel of column -1 of the driven left half-plane.

Bit i of the row is cell -(i+1); column 0 carries the drive c(t) = (t + f) mod 2. A 2-automatic sequence has a
finite 2-kernel, so the number of distinct subsequences a(2^k n + r), k <= K, truncated to M terms, stays bounded
as K grows; for a sequence without that structure it grows like 2^(K+1). Rule 30 is the contrast.
A prefix count is a consistency check, not a proof of automaticity.

usage: rule90_kernel.py [N_LOG2=16] [K=8] [SEEDS=6]
"""
import random
import sys


def column(rule, y_bits, f, n):
    width = len(y_bits) + n + 2
    mask = (1 << width) - 1
    R = sum(b << i for i, b in enumerate(y_bits))
    out = []
    for t in range(n):
        out.append(R & 1)
        right = ((R << 1) | ((t + f) & 1)) & mask
        R = ((R >> 1) ^ (right if rule == 90 else (R | right))) & mask
    return out


def kernel_sizes(a, K):
    M = len(a) >> K
    seen, sizes = set(), []
    for k in range(K + 1):
        for r in range(1 << k):
            seen.add(tuple(a[r + (n << k)] for n in range(M)))
        sizes.append(len(seen))
    return M, sizes


def main():
    nlog = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    K = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    seeds = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    rng = random.Random(20261206)
    n = 1 << nlog
    for s in range(seeds):
        w = rng.randint(4, 16)
        y = [rng.randint(0, 1) for _ in range(w - 1)] + [1]
        for f in (0, 1):
            for rule in (90, 30):
                M, sizes = kernel_sizes(column(rule, y, f, n), K)
                print(f"rule {rule} f {f} y {''.join(map(str, y))} N {n} M {M} kernel<=k: {sizes}", flush=True)


if __name__ == "__main__":
    main()
