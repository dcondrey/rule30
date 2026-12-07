"""Shared definitions for the 0111-wall termination experiments.

Rows are integers, cell j at bit j-1. G is one 0111 block from the zero phase. certified(y) tests
membership of the 20-prefix in S20 (../safe-invariant/safe_L20.npy) or of the (13+7m)-prefix in the
pumped family C_m, built here from its words; no code from other experiment directories is imported.
"""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S20 = bytes(np.load(HERE.parent / "safe-invariant" / "safe_L20.npy").astype(np.uint8))
M20 = (1 << 20) - 1


def U(y, b):
    return ((y << 1) | b) ^ (y | (y >> 1))


def G(y):
    return U(U(U(U(y, 0), 1), 1), 1)


def in_H(y):
    return (y & 31) in (8, 16, 24)


def word(s):
    return sum(1 << i for i, c in enumerate(s) if c == "1")


P, QA, QB = word("0100110"), word("01010110"), word("00100101")
HA = {g for g in range(32) if not (g & 1) and ((g >> 1) & 1 or not (g >> 2) & 3)}
HB = {g for g in range(32)
      if (not (g & 1) or ((g >> 1) & 1 and (g >> 2) & 1 and (g >> 4) & 1))
      and (not ((g >> 2) & 1 and (g >> 3) & 1) or (g >> 1) & 1)}
assert len(HA) == 10 and len(HB) == 16


def cm_member(y):
    """m if the (13+7m)-prefix of y lies in C_m, else None."""
    m = 0
    while y & 127 == P:
        y >>= 7
        m += 1
    q, g = y & 255, (y >> 8) & 31
    if (q == QA and g in HA) or (q == QB and g in HB):
        return m
    return None


def certified(y):
    return bool(S20[y & M20]) or cm_member(y) is not None


def orbit_visits(y, cap=6000):
    """(list of blocks k with G^k(y) in H, entry block). Raises if not certified by cap."""
    vis = []
    for k in range(cap):
        if certified(y):
            return vis, k
        if in_H(y):
            vis.append(k)
        y = G(y)
    raise RuntimeError("not certified by %d" % cap)
