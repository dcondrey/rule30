#!/usr/bin/env python3
"""Second-order reversible lift of Rule 30: exact checks behind RESULTS-second-order-reversible-lift.md.

The lift is u(t+1) = R(u(t)) XOR u(t-1) for an elementary rule R (Fredkin's
second-order construction).  It is reversible for every R, with inverse
u(t-1) = R(u(t)) XOR u(t+1).  This script checks that the lift is implemented
reversibly, then measures what the lift does to the object P1 is about: the
centre column of the single-cell seed.
"""

from __future__ import annotations

import argparse

Row = tuple[int, ...]


def rule_table(rule: int) -> list[int]:
    return [(rule >> i) & 1 for i in range(8)]


def step(row: Row, table: list[int]) -> Row:
    padded = (0, 0) + row + (0, 0)
    return tuple(
        table[4 * padded[i] + 2 * padded[i + 1] + padded[i + 2]]
        for i in range(len(padded) - 2)
    )[1:-1]


def lift(prev: Row, cur: Row, steps: int, table: list[int]) -> list[Row]:
    rows = [cur]
    for _ in range(steps):
        prev, cur = cur, tuple(a ^ b for a, b in zip(step(cur, table), prev))
        rows.append(cur)
    return rows


def reversibility_control(steps: int, table: list[int]) -> bool:
    """Run the lift forward then invert it; the initial pair must come back."""
    width = 2 * steps + 9
    mid = width // 2
    zero = tuple([0] * width)
    delta = tuple(1 if i == mid else 0 for i in range(width))
    prev, cur = zero, delta
    for _ in range(steps):
        prev, cur = cur, tuple(a ^ b for a, b in zip(step(cur, table), prev))
    for _ in range(steps):
        prev, cur = tuple(x ^ y for x, y in zip(step(prev, table), cur)), prev
    return (prev, cur) == (zero, delta)


def left_cone_is_solid(rows: list[Row], mid: int) -> tuple[bool, object]:
    """Theorem 1: u(t,x) = 1 for every -t <= x <= 0.  Return the first exception."""
    for t, row in enumerate(rows):
        for offset in range(-t, 1):
            if row[mid + offset] != 1:
                return False, (t, offset)
    return True, None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=400)
    parser.add_argument("--cone-steps", type=int, default=120)
    args = parser.parse_args()

    table30 = rule_table(30)

    ok = reversibility_control(60, table30)
    print(f"reversibility control (forward 60, inverse 60): {'PASS' if ok else 'FAIL'}",
          flush=True)
    if not ok:
        raise SystemExit(1)

    width = 2 * args.cone_steps + 9
    mid = width // 2
    zero = tuple([0] * width)
    delta = tuple(1 if i == mid else 0 for i in range(width))
    rows = lift(zero, delta, args.cone_steps, table30)
    solid, exception = left_cone_is_solid(rows, mid)
    print(f"Theorem 1, closed left cone all ones through t={args.cone_steps}: "
          f"{solid} (first exception: {exception})", flush=True)

    width = 2 * args.steps + 9
    mid = width // 2
    zero = tuple([0] * width)
    delta = tuple(1 if i == mid else 0 for i in range(width))
    print(f"\ncentre column of the lift, {args.steps} steps:", flush=True)
    for label, prev in (("u(-1)=0", zero), ("u(-1)=delta", delta)):
        column = "".join(str(r[mid]) for r in lift(prev, delta, args.steps, table30))
        period = next(
            (p for p in range(1, 9)
             if all(column[i] == column[i % p] for i in range(len(column)))),
            None,
        )
        print(f"  {label:12s} ones={column.count('1'):4d}/{len(column)}  "
              f"period={period}  head={column[:40]}", flush=True)

    print("\nthe same lift applied to other elementary rules:", flush=True)
    for rule in (30, 45, 90, 110, 150):
        table = rule_table(rule)
        column = "".join(str(r[mid]) for r in lift(zero, delta, 200, table))
        period = next(
            (p for p in range(1, 9)
             if all(column[i] == column[i % p] for i in range(len(column)))),
            None,
        )
        print(f"  rule {rule:3d}: period={str(period):4s} head={column[:40]}",
              flush=True)

    print("\nunlifted Rule 30 centre column for comparison:", flush=True)
    row = delta
    column = [row[mid]]
    for _ in range(40):
        row = step(row, table30)
        column.append(row[mid])
    print(f"  {''.join(map(str, column))}", flush=True)


if __name__ == "__main__":
    main()
