"""Finite prefix closures certify K avoidance without a prescribed attractor."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from supports import K, nonnegative


def block_image(prefix: int, exterior: int, width: int) -> int:
    row = prefix | (exterior << width)
    for wall in (0, 0, 0, 1):
        row = ((row << 1) | wall) ^ (row | (row >> 1))
    return row & ((1 << width) - 1)


@dataclass(frozen=True)
class ClosureResult:
    status: str
    width: int
    initial: int
    states: frozenset[int]
    escape_path: tuple[tuple[int, int, int], ...] = ()


def avoidance_closure(prefix: int, width: int, max_states: int) -> ClosureResult:
    nonnegative(prefix, "prefix")
    nonnegative(width, "width")
    nonnegative(max_states, "max_states")
    if width < 4 or prefix >= 1 << width or max_states < 1:
        raise ValueError("closure needs width >= 4, a fitting prefix, and max_states >= 1")
    seen = {prefix}
    if prefix & 15 in K:
        return ClosureResult("abstract_escape", width, prefix, frozenset(seen))
    pending = deque((prefix,))
    parent: dict[int, tuple[int, int] | None] = {prefix: None}
    while pending:
        current = pending.popleft()
        for exterior in range(16):
            successor = block_image(current, exterior, width)
            if successor & 15 in K:
                path = [(current, exterior, successor)]
                predecessor = current
                while parent[predecessor] is not None:
                    previous, previous_exterior = parent[predecessor]
                    path.append((previous, previous_exterior, predecessor))
                    predecessor = previous
                path.reverse()
                return ClosureResult("abstract_escape", width, prefix, frozenset(seen), tuple(path))
            if successor not in seen:
                if len(seen) == max_states:
                    return ClosureResult("state_budget", width, prefix, frozenset(seen))
                seen.add(successor)
                parent[successor] = current, exterior
                pending.append(successor)
    return ClosureResult("certified_avoidance", width, prefix, frozenset(seen))


def verify_closure(result: ClosureResult) -> None:
    if result.status != "certified_avoidance" or result.initial not in result.states:
        raise ValueError("result is not an avoidance certificate")
    from verify import numbered_block

    assert result.width >= 4
    for state in result.states:
        assert 0 <= state < 1 << result.width and state & 15 not in K
        for exterior in range(16):
            assert numbered_block(state, exterior, result.width)[0] in result.states
