"""Exact space-time fields in the right-edge coordinate j = t - i.

Row t is an integer whose bit j is u(t, j); the singleton cone is 0 <= j <= 2t.
Rule 30:  u(t+1,j) = u_j ^ (u_(j-1) | u_(j-2))     (G of RESULTS-p3-dyadic-sections)
Rule 150: u(t+1,j) = u_j ^ u_(j-1) ^ u_(j-2)       ((1+X+X^2)^t, Newton round 1)
Rule 90:  u(t+1,j) = u_j ^ u_(j-2)                 ((1+X^2)^t)
Newton round 2: v(t+1) from reference a(t) = (1+X+X^2)^t by equation (1) of
RESULTS-p3-newton-strip-floquet.md:
  v'_j = v_j + (1+a_(j-2)) v_(j-1) + (1+a_(j-1)) v_(j-2) + a_(j-1) a_(j-2).
"""

from __future__ import annotations

import random


def rows_rule30(T: int, seed: int = 1) -> list[int]:
    r = [seed]
    for _ in range(T):
        x = r[-1]
        r.append(x ^ ((x << 1) | (x << 2)))
    return r


def rows_rule150(T: int, seed: int = 1) -> list[int]:
    r = [seed]
    for _ in range(T):
        x = r[-1]
        r.append(x ^ (x << 1) ^ (x << 2))
    return r


def rows_rule90(T: int, seed: int = 1) -> list[int]:
    r = [seed]
    for _ in range(T):
        x = r[-1]
        r.append(x ^ (x << 2))
    return r


def rows_newton2(T: int) -> list[int]:
    a = rows_rule150(T)
    v = [1]
    for t in range(T):
        x, ref = v[-1], a[t]
        width = 2 * t + 3
        mask = (1 << (width + 1)) - 1
        nref = ~ref & mask
        nxt = x ^ (((nref << 2) | 3) & (x << 1)) ^ (((nref << 1) | 1) & (x << 2)) ^ ((ref << 1) & (ref << 2))
        v.append(nxt & mask)
    return v


def rows_random(T: int, seed: int = 20261012) -> list[int]:
    rng = random.Random(seed)
    return [rng.getrandbits(2 * t + 1) | (1 if t == 0 else 0) for t in range(T + 1)]


def literal_rule30(T: int) -> list[list[int]]:
    """Independent standard-coordinate lookup simulation (no shifts)."""
    w = 2 * T + 3
    row = [0] * w
    row[T + 1] = 1
    out = [row]
    for _ in range(T):
        row = [(30 >> (4 * (row[x - 1] if x else 0) + 2 * row[x]
                       + (row[x + 1] if x + 1 < w else 0))) & 1 for x in range(w)]
        out.append(row)
    return out


def literal_newton2_cell(T: int) -> list[list[int]]:
    """Independent Newton round 2 from numbered Rule 30 truth-table derivatives,
    in the right-edge coordinate, list-based."""
    def gate(l, c, r):
        return (30 >> (4 * l + 2 * c + r)) & 1

    a = [[1]]
    for t in range(T):
        p = a[-1] + [0, 0]
        a.append([p[j] ^ (p[j - 1] if j >= 1 else 0) ^ (p[j - 2] if j >= 2 else 0)
                  for j in range(2 * t + 3)])
    v = [[1]]
    for t in range(T):
        ref = a[t] + [0, 0, 0]
        cur = v[-1] + [0] * (len(ref) - len(v[-1]))
        nxt = []
        for j in range(2 * t + 3):
            # gate inputs in moving order (j, j-1, j-2)
            rr = [ref[j - k] if j - k >= 0 else 0 for k in range(3)]
            cc = [cur[j - k] if j - k >= 0 else 0 for k in range(3)]
            val = gate(*rr)
            for k in range(3):
                tg = rr[:]
                tg[k] ^= 1
                val ^= (gate(*tg) ^ gate(*rr)) & (cc[k] ^ rr[k])
            nxt.append(val)
        v.append(nxt)
    return v


def blocks(rows: list[int], L: int):
    """Yield (n, J, V_L(n,J)) for every block meeting the cone at times 2^L n."""
    m = 1 << L
    mask = (1 << m) - 1
    for n in range(len(rows) // m + (1 if (len(rows) - 1) % m == 0 else 0)):
        t = m * n
        if t >= len(rows):
            break
        x = rows[t]
        for J in range((2 * t) // m + 1):
            yield n, J, (x >> (m * J)) & mask
