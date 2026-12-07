"""Shielding prefixes: does a finite prefix determine the whole response under a periodic drive?

Topological reading of the exclusion criterion.  If every infinite right row R
has an eventually periodic response rho_R on the zero set of the drive c, the
continuous map R -> rho_R has countable image, so Cantor space is a countable
union of the closed fibres and, by Baire, some fibre has interior: a cylinder
[u] on which the whole response (at every time, not only on the zero set) is
the same for every tail.  Call such a u a *shielding prefix*.  Existence of a
shielding prefix is therefore necessary for the all-infinite-rows hypothesis
of the criterion; it is finitely testable prefix by prefix.

For a prefix u of length n the *breach time* beta(u) is the first t at which
x_1(t) takes both values over the free tail (cells n+1, n+2, ...).  Since
x_1(t) reads cells 1..t+1 only, beta(u) is decided exactly by a bit-sliced
cone over the free cells n+1..n+F for all t <= n+F-1.  u shields iff
beta(u) = infinity; a u with beta(u) > n+F-1 is a candidate to re-test wider.

Run:  uv run --no-project python shielding_prefix.py
"""
import itertools
import sys

FREE = 14          # free tail cells; horizon per prefix is n + FREE - 1
MAXN = 12          # prefix lengths 1..MAXN
DRIVES = ("01", "001", "011", "0001", "0011", "0111", "01111111", "1" * 9 + "0")


def masks(free):
    n = 1 << free
    full = (1 << n) - 1
    out = []
    for i in range(free):
        block = ((1 << (1 << i)) - 1) << (1 << i)
        m, size = block, 1 << (i + 1)
        while size < n:
            m |= m << size
            size <<= 1
        out.append(m)
    return full, out


def breach(drive, prefix, free, full, free_masks):
    cells = [full if b else 0 for b in prefix] + list(free_masks)
    horizon = len(cells) - 1
    for t in range(horizon):
        if cells[0] not in (0, full):
            return t
        b = full if drive[t % len(drive)] else 0
        cells = [(b if i == 0 else cells[i - 1]) ^ (cells[i] | cells[i + 1]) for i in range(len(cells) - 1)]
    if cells[0] not in (0, full):
        return horizon
    return None   # no breach within the horizon


if __name__ == "__main__":
    full, fm = masks(FREE)
    for d in DRIVES:
        drive = [int(ch) for ch in d]
        print(f"drive {d}: n, max breach time over prefixes of length n (horizon n+{FREE-1}), prefixes with no breach in horizon")
        for n in range(1, MAXN + 1):
            best, unbreached = -1, []
            for u in itertools.product((0, 1), repeat=n):
                b = breach(drive, u, FREE, full, fm)
                if b is None:
                    unbreached.append("".join(map(str, u)))
                else:
                    best = max(best, b)
            tag = f"  {n:2d}  max beta = {best:3d}  unbreached = {len(unbreached)}"
            if unbreached and len(unbreached) <= 4:
                tag += "  " + " ".join(unbreached)
            print(tag, flush=True)
