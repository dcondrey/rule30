"""Check the forced phase-zero pin on genuine finite Rule 30 space-time diagrams.

Usage: PYTHONDONTWRITEBYTECODE=1 uv run --offline --no-project python -B genuine.py [samples] [seed]

Construction.  Pick a random finite right row (cells 1..w), a random centre prefix
of length P, then a rotation of (001) repeated, total length N.  The right half
evolves from the centre column alone, which gives x_1(t).  Column -1 is solved from
the pin c(t+1) = x_(-1)(t) XOR (c(t) OR x_1(t)), and each further left column from
left permutivity x_t(-k-1) = x_(t+1)(-k) XOR (x_t(-k) OR x_t(-k+1)).  This yields a
finite initial row (cells -(N-1)..w).  That row is then evolved independently by
the eight-entry Rule 30 table on an explicit cell list, and its centre must equal
the prescribed column for N-1 steps (otherwise the sample is rejected as a
construction bug, which raises).

Checks on the simulated diagram, with T0 the first time >= P with
c(T0) = c(T0+1) = 0 (so c(T0+2) = 1):
  (a) x_1(T0+3k) = 0 and x_(-1)(T0+3k) = 0 for every k >= 8 in range;
  (b) x_(-1)(T0+3k+2) = 1 and x_(-1)(T0+3k+1) = 1 XOR x_2(T0+3k) for k >= 8;
  (c) the left-row integer (bit j = cell -(j+1)) obeys x_(t+1) = H_(c(t))(x_t);
  (d) at every phase-0 time T >= T0+24 with T+3 in range, the dual's branch read as
      (low x_T, low x_(T+1)) is 00 or 01, x_T & 7 equals that branch's block in
      ../tp3-001-dual (4 or 6), and x_T >> 3 equals the prefix word's action on x_(T+3);
  (e) the delay is real: some sample has x_1(T0+21) = 1 (counted, not required per sample).
Writes genuine.json.
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "tp3-001-dual"))

from period3_011_zero_tail_dual import word_action  # noqa: E402
from tp3_001_dual import BLOCK, BRANCHES, PREFIX  # noqa: E402

RULE30 = {(a, b, c): a ^ (b | c) for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def h30(x: int, c: int) -> int:
    return (x >> 1) ^ (x | (x << 1)) ^ (c & (1 - (x & 1)))


def right_half(row, centre, T):
    """x[t][i] for i = 1..len, driven by the centre; row lists cells 1..w."""
    width = len(row) + T + 2
    cur = list(row) + [0] * (width - len(row))
    out = [cur]
    for t in range(T):
        nxt = []
        for i in range(width):
            left = centre[t] if i == 0 else cur[i - 1]
            right = cur[i + 1] if i + 1 < width else 0
            nxt.append(left ^ (cur[i] | right))
        cur = nxt
        out.append(cur)
    return out  # out[t][i-1] = x_t(i)


def build(rng, rot, right=None, P=None, K=None):
    w = rng.randint(0, 30)
    P = rng.randint(0, 12) if P is None else P
    K = rng.randint(10, 16) if K is None else K
    word = [(0, 0, 1)[(rot + i) % 3] for i in range(3)]
    centre = [rng.randint(0, 1) for _ in range(P)] + word * K
    N = len(centre)
    if right is None:
        right = [rng.randint(0, 1) for _ in range(w)]
    R = right_half(right, centre, N - 1)
    # columns: col[k][t] = x_t(-k) for k >= 1, col[0] = centre
    col = {0: centre}
    col[1] = [centre[t + 1] ^ (centre[t] | R[t][0]) for t in range(N - 1)]
    for k in range(1, N - 1):
        prev, cur = col[k - 1], col[k]
        col[k + 1] = [cur[t + 1] ^ (cur[t] | prev[t]) for t in range(len(cur) - 1)]
    left0 = [col[k][0] for k in range(1, N)]  # cells -1 .. -(N-1)
    return centre, right, left0, P


def simulate(left0, c0, right, T):
    """Explicit cell list from -(len(left0)+T+2) to len(right)+T+2."""
    pad = T + 3
    cells = [0] * pad + list(reversed(left0)) + [c0] + list(right) + [0] * pad
    origin = pad + len(left0)
    rows = [cells]
    for _ in range(T):
        prev = rows[-1]
        n = len(prev)
        rows.append([RULE30[(prev[i - 1] if i else 0, prev[i], prev[i + 1] if i + 1 < n else 0)]
                     for i in range(n)])
    return rows, origin


def left_int(row, origin):
    x = 0
    for j in range(origin):
        x |= row[origin - 1 - j] << j
    return x


def check(samples: int, seed: int) -> dict:
    rng = random.Random(seed)
    stats = {"samples": 0, "forced_checks": 0, "wallmap_checks": 0, "dual_checks": 0,
             "x1_at_T0_plus_21_is_1": 0, "branch_counts": {"00": 0, "01": 0},
             "by_rotation": {0: 0, 1: 0, 2: 0}}
    for s in range(samples):
        rot = s % 3
        centre, right, left0, P = build(rng, rot)
        N = len(centre)
        rows, o = simulate(left0, centre[0], right, N - 1)
        got = [r[o] for r in rows]
        assert got == centre, "construction does not realise the centre"
        T0 = next(t for t in range(P, N - 2) if centre[t] == 0 and centre[t + 1] == 0)
        X = [left_int(r, o) for r in rows]
        for t in range(N - 2):
            assert h30(X[t], centre[t]) == X[t + 1], ("wall map", s, t)
            stats["wallmap_checks"] += 1
        if T0 + 21 < N - 1 and rows[T0 + 21][o + 1] == 1:
            stats["x1_at_T0_plus_21_is_1"] += 1
        k = 8
        while T0 + 3 * k + 3 < N:
            T = T0 + 3 * k
            r0, r1, r2 = rows[T], rows[T + 1], rows[T + 2]
            assert r0[o + 1] == 0, ("x_1 forced", s, T)
            assert r0[o - 1] == 0, ("x_-1 phase 0", s, T)
            assert r1[o - 1] == 1 ^ r0[o + 2], ("x_-1 phase 1", s, T)
            assert r2[o - 1] == 1, ("x_-1 phase 2", s, T)
            stats["forced_checks"] += 1
            if T + 4 < N:
                d = (X[T] & 1, X[T + 1] & 1)
                b = BRANCHES.index(d)
                assert d in ((0, 0), (0, 1))
                assert X[T] & 7 == BLOCK[b]
                bits = X[T].bit_length() + X[T + 3].bit_length() + 8
                image, _ = word_action(PREFIX[b], X[T + 3], bits)
                assert image == (X[T] >> 3) % (1 << bits), ("dual macro", s, T)
                stats["dual_checks"] += 1
                stats["branch_counts"]["%d%d" % d] += 1
            k += 1
        stats["samples"] += 1
        stats["by_rotation"][rot] += 1
    return stats


def delay_witness(row_int: int = 2544) -> dict:
    """Right row 2544 (cell j = bit j-1) has x_1(21) = 1 under 001 from phase 0."""
    rng = random.Random(0)
    right = [(row_int >> j) & 1 for j in range(row_int.bit_length())]
    centre, right, left0, _ = build(rng, 0, right=right, P=0, K=12)
    rows, o = simulate(left0, centre[0], right, len(centre) - 1)
    assert [r[o] for r in rows] == centre
    out = {"right_row_int": row_int, "x1_21": rows[21][o + 1], "x_minus1_21": rows[21][o - 1],
           "x1_24": rows[24][o + 1], "x_minus1_24": rows[24][o - 1]}
    assert out["x1_21"] == 1 and out["x_minus1_21"] == 1 and out["x1_24"] == 0 and out["x_minus1_24"] == 0
    return out


def main():
    samples = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261007
    stats = check(samples, seed)
    stats["delay_witness"] = delay_witness()
    stats["seed"] = seed
    stats["status"] = "all assertions passed"
    (HERE / "genuine.json").write_text(json.dumps(stats, indent=1) + "\n")
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
