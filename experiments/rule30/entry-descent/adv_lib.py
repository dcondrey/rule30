"""Shared machinery for the adversarial budget study (0111-driven half-line, Rule 30).

Row = int y with bit j-1 = x_j at a time 4k. G = four driven updates from phase 0.
b_k(y) = G^k(y) & 1, counted from k = 0.
Certified entry at block k: the 20-prefix of G^k(y) is in safe_L20.npy, or its (13+7m)-prefix is in
the pumped family C_m of ../safe-invariant/pumped_check.py. Both sets are closed for every exterior
and zero at x_1, so b_j = 0 for all j >= k once either test fires. For C_m the only candidate m is
the number m0 of leading P = 0100110 blocks (value 50): neither Q_A nor Q_B starts with P.
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SAFE = HERE.parent / "safe-invariant"
sys.path.insert(0, str(SAFE))
from pumped_check import C, P, QA, QB  # noqa: E402

D = (0, 1, 1, 1)
M20 = (1 << 20) - 1
PNUM = 50
assert QA[:7] != P and QB[:7] != P and sum(int(ch) << i for i, ch in enumerate(P)) == PNUM

S20 = bytes(np.load(SAFE / "safe_L20.npy").astype(np.uint8))
_CM = {}


def cm(m):
    s = _CM.get(m)
    if s is None:
        s = _CM[m] = frozenset(C(m))
    return s


def G(y):
    for c in D:
        y = ((y << 1) | c) ^ (y | (y >> 1))
    return y


def certified(y):
    """Return 'S20', 'C<m>' or None."""
    if S20[y & M20]:
        return "S20"
    m = 0
    while (y >> (7 * m)) & 127 == PNUM:
        m += 1
    if (y & ((1 << (13 + 7 * m)) - 1)) in cm(m):
        return "C%d" % m
    return None


def run(y, cap=4000):
    """Bad-event times k (b_k = 1) before certified entry, the entry block, and its certificate.
    entry is None if the cap is hit (counts then are not final)."""
    bad = []
    for k in range(cap + 1):
        why = certified(y)
        if why:
            return bad, k, why
        if y & 1:
            bad.append(k)
        y = G(y)
    return bad, None, None


def N(y, cap=4000):
    bad, e, _ = run(y, cap)
    if e is None:
        raise RuntimeError("seed %d not certified within %d blocks" % (y, cap))
    return len(bad)
