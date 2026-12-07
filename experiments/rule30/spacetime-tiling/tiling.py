"""The Rule 30 spacetime diagram as a tiling by 4-cell units, and what its
parity structure does and does not buy.

The unit is the closed neighbourhood of one application of the rule:

        a   b   c        (t,   x-1) (t, x) (t, x+1)
            d            (t+1, x)

with d = a XOR (b OR c).  Eight of the sixteen assignments are legal, so the
diagram is a two-dimensional subshift of finite type on those eight tiles.

The structural fact the frame exposes: of the four sites, a, c and d all share
one parity of (t+x) and b has the other.  The tile therefore reads three cells
of one sublattice and exactly one of the other, and that one enters only
through the OR.  Hence the exact dichotomy

    c = 1  =>  d = NOT a          (the other sublattice is irrelevant)
    c = 0  =>  d = a XOR b        (the sublattices are coupled)

which is the Rule 18 kink method's entry point.  The measurement below is
whether the coupling is rare enough for that method to apply.  It is not.

Run: uv run --with numpy python tiling.py [T]
Spec: uv run --with pytest --with numpy python -m pytest -q
"""

from __future__ import annotations

import sys

import numpy as np


def legal_tiles(rule: int = 30):
    """The (a,b,c) -> d table; d is determined, so there are exactly 8 tiles."""
    out = {}
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                out[(a, b, c)] = (a ^ (b | c)) if rule == 30 else (a ^ c)
    return out


def determinism_directions(rule: int = 30):
    """Which of the four sites is a function of the other three.

    Two of four for Rule 30: d (the rule) and a (left permutivity).  Solving
    for b or c fails because the OR is not invertible in either argument.
    """
    tiles = legal_tiles(rule)
    legal = {(a, b, c, d) for (a, b, c), d in tiles.items()}
    out = {}
    for i, name in enumerate("abcd"):
        seen: dict[tuple, set] = {}
        for q in legal:
            key = q[:i] + q[i + 1:]
            seen.setdefault(key, set()).add(q[i])
        out[name] = all(len(v) == 1 for v in seen.values())
    return out


def cone(T: int, rule: int = 30):
    g = np.zeros((T + 1, 2 * T + 3), dtype=np.uint8)
    z = T + 1
    g[0, z] = 1
    for t in range(1, T + 1):
        a, b, c = g[t - 1, :-2], g[t - 1, 1:-1], g[t - 1, 2:]
        g[t, 1:-1] = (a ^ (b | c)) if rule == 30 else (a ^ c)
    return g, z


def coupling_density(T: int):
    """Fraction of interior sites whose tile is on the coupled (c = 0) branch,
    and a check that the c = 1 branch really is sublattice-independent."""
    g, z = cone(T)
    tot = live = 0
    for t in range(1, T):
        xs = np.arange(-t + 1, t)
        a = g[t, z + xs - 1]
        c = g[t, z + xs + 1]
        d = g[t + 1, z + xs]
        sat = c == 1
        assert np.array_equal(d[sat], 1 - a[sat]), t
        tot += xs.size
        live += int((~sat).sum())
    return live / tot


def _main(T: int) -> None:
    print(f"T = {T}\n")
    print("[1] the 8 legal tiles, (a,b,c) -> d")
    for (a, b, c), d in sorted(legal_tiles().items()):
        print(f"    {a}{b}{c} -> {d}", end="")
    print("\n\n[2] which site is a function of the other three")
    for name, ok in determinism_directions().items():
        print(f"    {name}: {'determined' if ok else 'NOT determined'}")
    print("    (two directions of four; the two failures are the OR's arguments)")
    print("\n[3] parity of (t+x) relative to site b")
    for name, s in (("a", -1), ("b", 0), ("c", +1), ("d", +1)):
        print(f"    {name}: shifted {s:+d}, "
              f"{'same as b' if s % 2 == 0 else 'opposite to b'}")
    print("\n[4] how often is the coupling live?")
    rho = coupling_density(T)
    print(f"    c = 1, autonomous (d = NOT a): {1 - rho:.4f} of interior sites")
    print(f"    c = 0, coupled   (d = a XOR b): {rho:.4f}")
    print("    A background needs the autonomous branch to dominate. It does not.")


if __name__ == "__main__":
    _main(int(sys.argv[1]) if len(sys.argv) > 1 else 2000)
