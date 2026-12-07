"""Exact finite-seed Newton supports, including a prescribed right-wall drive."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


Support = frozenset[int]
EMPTY: Support = frozenset()
K = frozenset((4, 12, 14))


def nonnegative(value: int, name: str) -> None:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


def bits(values: Sequence[int]) -> tuple[int, ...]:
    result = tuple(values)
    if any(type(value) is not int or value not in (0, 1) for value in result):
        raise ValueError("bits must be integers zero or one")
    return result


def evaluate(support: Support, time: int) -> int:
    nonnegative(time, "time")
    return sum(index & time == index for index in support) & 1


def shift(support: Support, amount: int) -> Support:
    """Newton support of f(t+amount), by Vandermonde and Lucas."""
    nonnegative(amount, "amount")
    result: set[int] = set()
    submask = amount
    while True:
        result.symmetric_difference_update(
            index - submask for index in support if index >= submask
        )
        if submask == 0:
            break
        submask = (submask - 1) & amount
    return frozenset(result)


def integrate_or(
    left: Support, right: Support, initial: int, limit: int | None = None
) -> Support:
    if type(initial) is not int or initial not in (0, 1):
        raise ValueError("initial must be zero or one")
    if limit is not None:
        nonnegative(limit, "limit")
    source = set(left ^ right)
    for a in left:
        for b in right:
            index = a | b
            if limit is None or index < limit:
                source.symmetric_difference_update((index,))
    result = {index + 1 for index in source if limit is None or index < limit}
    if initial:
        result.add(0)
    return frozenset(result)


def finite_seed_supports(
    initial: Sequence[int], depth: int, horizon: int | None = None
) -> tuple[Support, ...]:
    """a[j] is the initial cell at position -j; return depths 0..depth."""
    seed = bits(initial)
    nonnegative(depth, "depth")
    if horizon is not None:
        nonnegative(horizon, "horizon")
    rows: list[Support] = []
    for j in range(depth + 1):
        rows.append(
            integrate_or(
                rows[j - 1] if j >= 1 else EMPTY,
                rows[j - 2] if j >= 2 else EMPTY,
                seed[j] if j < len(seed) else 0,
                horizon,
            )
        )
    return tuple(rows)


@dataclass(frozen=True)
class DrivenSupports:
    seed: int
    drive: tuple[int, ...]
    horizon: int
    origins: tuple[int, ...]
    rows: tuple[Support, ...]

    def cell(self, time: int, position: int) -> int:
        nonnegative(time, "time")
        nonnegative(position, "position")
        if time > self.horizon:
            raise ValueError("time exceeds the certified horizon")
        if position == 0:
            return self.drive[time % len(self.drive)]
        j = self.seed.bit_length() + time - position
        if j < 0:
            return 0
        return evaluate(self.rows[j], time - self.origins[j])

    def prefix(self, time: int, width: int = 4) -> int:
        nonnegative(width, "width")
        return sum(self.cell(time, i + 1) << i for i in range(width))

    def first_k_entry(self) -> int | None:
        if self.drive != (0, 0, 0, 1):
            raise ValueError("K is defined for the phase-zero 0001 drive")
        return next(
            (time for time in range(0, self.horizon + 1, 4)
             if self.prefix(time) in K),
            None,
        )


def driven_supports(
    seed: int, horizon: int, drive: Sequence[int] = (0, 0, 0, 1)
) -> DrivenSupports:
    """Finite tail supports, clipped at H-tau[j] without losing a cone bit."""
    nonnegative(seed, "seed")
    nonnegative(horizon, "horizon")
    wall = bits(drive)
    if not wall:
        raise ValueError("drive must be nonempty")
    edge = seed.bit_length()
    rows: list[Support] = []
    origins: list[int] = []
    for j in range(edge + horizon):
        origin = max(0, j - edge + 1)
        left = rows[j - 1] if j >= 1 else EMPTY
        right = rows[j - 2] if j >= 2 else EMPTY
        left_origin = origins[j - 1] if j >= 1 else 0
        right_origin = origins[j - 2] if j >= 2 else 0
        if j < edge:
            initial = (seed >> (edge - j - 1)) & 1
        else:
            clock = origin - 1
            initial = wall[clock % len(wall)] ^ (
                evaluate(left, clock - left_origin)
                | evaluate(right, clock - right_origin)
            )
        rows.append(
            integrate_or(
                shift(left, origin - left_origin),
                shift(right, origin - right_origin),
                initial,
                horizon - origin,
            )
        )
        origins.append(origin)
    return DrivenSupports(seed, wall, horizon, tuple(origins), tuple(rows))
