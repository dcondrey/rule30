"""Shared exact machinery (proof side). Row y: bit j-1 = x_j at a zero-phase time. G = one block."""
import sys
from pathlib import Path
ED = Path(__file__).resolve().parents[2] / "entry-descent"
sys.path.insert(0, str(ED))
from adv_lib import certified  # noqa: E402  (S20 / C_m terminal certificates)

D = (0, 1, 1, 1)


def step(y, c):
    return ((y << 1) | c) ^ (y | (y >> 1))


def G(y):
    for c in D:
        y = step(y, c)
    return y


def inH(y):
    return y % 32 in (8, 16, 24)


def h_visits(y, cap=4000):
    """Blocks k < entry with G^k(y) in H, plus the rows; entry block (certified) or None."""
    vis = []
    for k in range(cap):
        if certified(y):
            return vis, k
        if inH(y):
            vis.append((k, y))
        y = G(y)
    return vis, None


def bits(y, n):
    return "".join(str((y >> i) & 1) for i in range(n))
