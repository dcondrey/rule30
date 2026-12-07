"""Forced-bit test for the immortal pinned 011 set (strategy S2, section-3 analogue).
Every residue r < 8^K accepting K macros extends to an immortal 2-adic point
(each coding-tree node has exactly two children, asserted). If bit j < 3K takes
both values over these 2^K residues, no finite-support proof can rest on bit j
being forced at time zero. Prints, for each j < 3K, the set of values taken.
Usage: uv run python forced_bits.py K
"""
import sys

K = int(sys.argv[1])
sys.argv[1:] = ['0']
from verify_integer import accepts  # noqa: E402

level = [0]
for k in range(K):
    nxt = []
    for r in level:
        kids = [r + q * 8 ** k for q in range(8) if accepts(r + q * 8 ** k, k + 1)]
        assert len(kids) == 2
        nxt += kids
    level = nxt
forced = []
for j in range(3 * K):
    vals = {(r >> j) & 1 for r in level}
    if len(vals) == 1:
        forced.append((j, vals.pop()))
print(f'K={K} residues={len(level)} forced_bits(j,value)={forced}')
