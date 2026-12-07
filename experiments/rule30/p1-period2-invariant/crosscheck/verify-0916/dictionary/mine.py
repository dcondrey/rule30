"""Referee's own forward form, triangle and evolution. Nothing here imports dictionary.py.

Forward form: x(t, 0) = t mod 2, x(t, -1) = l_t, left-permutivity
x(t, i-1) = x(t+1, i) XOR (x(t, i) OR x(t, i+1)), computed iteratively row by row from
the top of the cone downward (the document's HalfPlane is a recursive memo).
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

P1 = Path("experiments/rule30/p1-period2-invariant")
sys.path.insert(0, str(P1))
sys.dont_write_bytecode = True


def halfplane(col: dict[int, int]) -> dict[tuple[int, int], int]:
    """col: t -> l_t on [-1, t_max]. Returns X[(t, i)] on the cone t - i <= t_max + 1."""
    t_max = max(col)
    assert min(col) == -1 and set(col) == set(range(-1, t_max + 1))
    X: dict[tuple[int, int], int] = {}
    for t in range(-1, t_max + 1):
        X[(t, 0)] = t & 1
        X[(t, -1)] = col[t]
    for t in range(t_max, -2, -1):
        for i in range(-2, -(t_max + 1 - t) - 1, -1):
            X[(t, i)] = X[(t + 1, i + 1)] ^ (X[(t, i + 1)] | X[(t, i + 2)])
    return X


def pair(X, t: int, i: int) -> int:
    return 2 * X[(t, i)] + X[(t, i - 1)]


def col_from_endpoint(e) -> dict[int, int]:
    col = {-1: 1}
    for k, s in enumerate(e):
        h, lo = s >> 1, s & 1
        col[2 * k] = h
        col[2 * k + 1] = h ^ lo
    return col


# --- my own local tables, derived from the Rule 30 rule, not from psi_kernel

def my_cone(L: int, R: int) -> int:
    """L = pair at (t, i+2) = (x(t,i+2), x(t,i+1)); R = pair at (t+1, i+1) = (x(t+1,i+1), x(t+1,i)).
    Returns pair at (t, i) = (x(t,i), x(t,i-1)) by left-permutivity."""
    x_t_i2, x_t_i1 = L >> 1, L & 1
    x_t1_i1, x_t1_i = R >> 1, R & 1
    x_t_i = x_t1_i1 ^ (x_t_i1 | x_t_i2)
    x_t_im1 = x_t1_i ^ (x_t_i | x_t_i1)
    return 2 * x_t_i + x_t_im1


MY_CONE = tuple(tuple(my_cone(L, R) for R in range(4)) for L in range(4))


def my_boundary(e: int) -> int:
    """pair at (2u-1, -2) from e_u = pair(2u, -1), given (x(2u-1,-1), x(2u-1,0)) = (1,1):
    x(2u,-1) = x(2u-1,-2) XOR 1, x(2u,-2) = x(2u-1,-3) XOR (x(2u-1,-2) OR 1) = x(2u-1,-3) XOR 1."""
    h, lo = e >> 1, e & 1
    return 2 * (h ^ 1) + (lo ^ 1)


MY_BOUNDARY = tuple(my_boundary(e) for e in range(4))


def triangle(e, CONE=MY_CONE, BOUNDARY=MY_BOUNDARY) -> dict[tuple[int, int], int]:
    T: dict[tuple[int, int], int] = {}
    for u, s in enumerate(e):
        T[(u, -u - 1)] = s
        T[(u, -u)] = BOUNDARY[s]
        for d in range(-u + 1, u + 1):
            T[(u, d)] = CONE[T[(u - 1, d - 1)]][T[(u, d - 1)]]
    return T


def chart(u: int, d: int) -> tuple[int, int]:
    return u - d - 1, -(u + d + 2)


# --- forward evolution of a finite left row

def step(row: list[int], t: int) -> list[int]:
    """row holds positions -w..-1 (row[0] at -w); x(t, 0) = t mod 2; zeros left of -w.
    Returns the row at t+1 on positions -(w+1)..-1."""
    w = len(row)

    def x(i: int) -> int:
        if i == 0:
            return t & 1
        if i < -w:
            return 0
        return row[w + i]

    return [x(i - 1) ^ (x(i) | x(i + 1)) for i in range(-(w + 1), 0)]


def evolve(row0: list[int], t_max: int):
    """Returns (rows, col): rows[t] is the row at time t (positions -(w+t)..-1), col[t] = x(t,-1)."""
    rows = [list(row0)]
    for t in range(t_max):
        rows.append(step(rows[-1], t))
    col = [r[-1] for r in rows]
    return rows, col


def cell(rows, t: int, i: int) -> int:
    if i == 0:
        return t & 1
    r = rows[t]
    w = len(r)
    return 0 if i < -w else r[w + i]


def endpoint_word(col: list[int]) -> list[int]:
    return [2 * col[2 * k] + (col[2 * k] ^ col[2 * k + 1]) for k in range(len(col) // 2)]


def S(e: list[int], m: int) -> int:
    """consecutive k >= m with e_k in {1,2} and (k = 0 or not e_{k-1} = e_k = 1)."""
    n = 0
    for k in range(m, len(e)):
        if e[k] not in (1, 2):
            break
        if k > 0 and e[k - 1] == 1 and e[k] == 1:
            break
        n += 1
    return n


def backward_row(row0: list[int], depth: int) -> dict[int, int]:
    """Row t = -1 from the time-0 row and the pin (x(-1,0), x(-1,-1)) = (1,1), positions 0..-depth."""
    w = len(row0)

    def x0(i: int) -> int:
        return row0[w + i] if -w <= i <= -1 else 0

    xm = {0: 1, -1: 1}
    for i in range(-2, -depth - 1, -1):
        xm[i] = x0(i + 1) ^ (xm[i + 1] | xm[i + 2])
    return xm


def random_binary(n: int, rng: random.Random) -> tuple[int, ...]:
    return tuple(rng.choice((1, 2)) for _ in range(n))
