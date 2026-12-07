"""Shared helpers for the entry-descent exploration (dev_ files; scratch research code)."""
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
SI = HERE.parent / "safe-invariant"
sys.path.insert(0, str(SI))
from pumped_check import C  # noqa: E402

D = (0, 1, 1, 1)
S20 = np.load(SI / "safe_L20.npy")
MASK20 = (1 << 20) - 1
CM = {m: frozenset(C(m)) for m in range(10)}


def step(y, c):
    return ((y << 1) | c) ^ (y | (y >> 1))


def G(y):
    for c in D:
        y = step(y, c)
    return y


def R90G(y):
    for c in D:
        y = ((y << 1) | c) ^ (y >> 1)
    return y


def certified(y):
    """Return 'S20' / m / None: lift(S20) or C_m membership of the row y at a zero phase."""
    if S20[y & MASK20]:
        return "S20"
    for m, s in CM.items():
        if (y & ((1 << (13 + 7 * m)) - 1)) in s:
            return m
    return None


def orbit(y, kmax=4000):
    """Rows G^k(y) for k < entry (inclusive of entry row). Returns (rows, entry_k, cert)."""
    rows = []
    for k in range(kmax):
        rows.append(y)
        c = certified(y)
        if c is not None:
            return rows, k, c
        y = G(y)
    return rows, None, None


def bits(y, n):
    return "".join(str((y >> i) & 1) for i in range(n))
