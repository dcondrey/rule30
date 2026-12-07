"""Exhaustive period-two horizon of Rule 30 over rows of support radius w.

Independent of the rest of this directory.  The local rule is
`F(x)_i = x_{i-1} XOR (x_i OR x_{i+1})`.  For each of the 2^(2w+1) rows on the
cells -w..w (the zero row included) the centre column c(0), c(1), ... is read off,
and L is the length of its longest alternating prefix, `c(t) != c(t-1)` for
`1 <= t < L`.  Both phases (0101... and 1010...) are counted.  The prefix length
is the horizon index plus one, as in the constant-trace table of the appendix.

usage: python period_two_horizon.py [wmax=10]
"""
import sys


def alternating_prefix(row: int, w: int) -> int:
    off = w + 40
    x = row << (off - w)
    prev = (x >> off) & 1
    length = 1
    while True:
        x = (x << 1) ^ (x | (x >> 1))
        cur = (x >> off) & 1
        if cur == prev:
            return length
        prev = cur
        length += 1
        if length >= 40:
            raise RuntimeError("alternating prefix reached the 40-step cap")


def main() -> None:
    wmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print("w  longest alternating prefix  extremisers  H(2,w)=length-1")
    for w in range(1, wmax + 1):
        best, count = 0, 0
        for row in range(1 << (2 * w + 1)):
            n = alternating_prefix(row, w)
            if n > best:
                best, count = n, 1
            elif n == best:
                count += 1
        print(f"{w:<2} {best:<27} {count:<12} {best - 1}", flush=True)


if __name__ == "__main__":
    main()
