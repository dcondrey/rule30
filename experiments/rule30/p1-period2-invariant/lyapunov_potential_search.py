#!/usr/bin/env python3
"""Search for a genuine potential/Lyapunov certificate on the growing queue.

``RESULTS-QUEUE-WINDOW-PHASE-NO-GO.md`` rules out every fixed-radius end
window (plus queue length, endpoint/event data, and the exact total ``D8``
action) as a transition CONGRUENCE.  That theorem is about finite state
compression; it says nothing about a real- or integer-valued function
``Phi`` on the full queue that need not factor through any finite quotient
and only has to be provably monotone along an actual orbit.

This script pre-registers several candidate potentials over the exact
growing-queue cocycle of ``constant_tail_queue.py`` (the same object used by
the no-go theorem and by the ``(SEP)``/queue-mortality target in
``PROOF-STATE-CAPSULE.md``), and tests each for a strict-non-increase claim
along every legal orbit reachable from every legal starting queue up to a
bounded length.  A single strict increase anywhere in the searched space
falsifies the candidate as stated; this is a search, not an all-length proof
either way.

Each candidate below is pre-registered as (name, definition, monotonicity
claim, kill condition) BEFORE the code that tests it.  All candidates tested
here were falsified; see ``RESULTS-LYAPUNOV-POTENTIAL-SEARCH.md`` for the
exact witnesses and the discussion of why the search remains open.
"""

from __future__ import annotations

import argparse
import math
from collections import Counter, deque
from dataclasses import dataclass
from itertools import product
from typing import Callable

from constant_tail_queue import lifetime, normalize_queue, queue_step
from dyadic_periodicity_analyzer import IDENTITY, compose
from peel_lift_monoid import QUEUE_INPUT_ACTIONS


Vector = tuple[int, ...]
Transform = tuple[int, int, int, int]


# ---------------------------------------------------------------------------
# Orbit machinery (reused, not reinvented): repeatedly apply the exact queue
# cocycle from constant_tail_queue.py until it dies (queue_step returns None)
# or a step cap is hit.
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Orbit:
    tail: int
    start: Vector
    queues: tuple[Vector, ...]  # queues[0] == start; len(queues) == steps + 1
    states: tuple[int, ...]  # final_scan_state at each successful step
    death: int | None  # step index at which the orbit died, or None if capped


def run_orbit(start: Vector, tail: int, cap: int) -> Orbit:
    queues = [start]
    states: list[int] = []
    q = start
    for step in range(cap):
        result = queue_step(q, tail)
        if result is None:
            return Orbit(tail, start, tuple(queues), tuple(states), step)
        states.append(result.final_scan_state)
        q = normalize_queue(result.queue, tail)
        queues.append(q)
    return Orbit(tail, start, tuple(queues), tuple(states), None)


def legal_starting_queues(tail: int, max_length: int):
    """Every normalized-representative legal starting queue through max_length.

    Mirrors ``arbitrary_queue_census`` in ``constant_tail_queue.py``: the
    ternary alphabet ``{0,1,2}`` in interior positions is exhaustive because
    every four-symbol middle word has the same future as its ``3->1``
    normalization.
    """

    for length in range(1, max_length + 1):
        if length == 1:
            if tail in (1, 2):
                yield (tail,)
            continue
        for middle in product(range(3), repeat=length - 2):
            for last in (1, 2):
                yield (tail,) + middle + (last,)


def all_orbits(max_length: int, cap: int):
    for tail in (2, 3):
        for start in legal_starting_queues(tail, max_length):
            life = lifetime(start, tail, cap)
            if life is None or life < 2:
                # Either capped without dying, or too short to test a
                # monotonicity claim (need at least two successful steps).
                continue
            yield run_orbit(start, tail, life + 1)


# ---------------------------------------------------------------------------
# D8 word action and Cayley-graph distance from the identity, reused from
# constant_tail_queue_window_phase_no_go.py's word_action construction.
# ---------------------------------------------------------------------------


def word_action(word: Vector) -> Transform:
    action = IDENTITY
    for symbol in word:
        action = compose(QUEUE_INPUT_ACTIONS[symbol], action)
    return action


def _build_cayley_distance() -> dict[Transform, int]:
    generators = QUEUE_INPUT_ACTIONS[:3]
    dist = {IDENTITY: 0}
    frontier: deque[Transform] = deque([IDENTITY])
    while frontier:
        current = frontier.popleft()
        for generator in generators:
            following = compose(generator, current)
            if following not in dist:
                dist[following] = dist[current] + 1
                frontier.append(following)
    return dist


CAYLEY_DISTANCE = _build_cayley_distance()
assert len(CAYLEY_DISTANCE) == 8  # the queue-input action group is exactly D8


# ---------------------------------------------------------------------------
# Candidate potentials.  Each is pre-registered: name, definition (the
# function below), monotonicity claim, and a kill condition (what a
# falsifying orbit looks like).
# ---------------------------------------------------------------------------


def adjacent_equal_count(queue: Vector) -> int:
    """Count of adjacent equal pairs in the normalized queue (00/11/22 runs)."""

    return sum(1 for i in range(len(queue) - 1) if queue[i] == queue[i + 1])


def weighted_equal_count(queue: Vector) -> int:
    """Adjacent equal pairs weighted by distance from the scanned (right) end.

    Weight ``(n - i)`` favors pairs near the currently-active scan frontier,
    which is where the no-go doc's neutral ``00``/``11`` blocks act.
    """

    n = len(queue)
    return sum(
        (n - i) for i in range(len(queue) - 1) if queue[i] == queue[i + 1]
    )


def run_count(queue: Vector) -> int:
    """Number of maximal constant runs (a compressibility/complexity proxy)."""

    count = 1
    for i in range(1, len(queue)):
        if queue[i] != queue[i - 1]:
            count += 1
    return count


def symbol_entropy(queue: Vector) -> float:
    """Shannon entropy (bits) of the empirical symbol distribution."""

    n = len(queue)
    counts = Counter(queue)
    return -sum((v / n) * math.log2(v / n) for v in counts.values())


def zero_count(queue: Vector) -> int:
    return queue.count(0)


def two_count(queue: Vector) -> int:
    return queue.count(2)


def action_cayley_distance(queue: Vector) -> int:
    """D8 Cayley-graph distance from the identity of the nonleading action.

    This targets the same total ``D8`` action object used by the no-go
    theorem's equation (7), but as a real-valued distance rather than a
    finite-quotient membership test.  NOTE: the group is finite (diameter 2
    for the generators used here), so this candidate cannot possibly serve
    as a descent certificate over an orbit of unbounded length regardless of
    what the dynamics do; it is retained only as a negative control on the
    exact object named by the no-go theorem's equation (7).
    """

    return CAYLEY_DISTANCE[word_action(queue[1:])]


# ---------------------------------------------------------------------------
# Intensive (density) candidates.  The queue grows by exactly one symbol on
# every successful step, so any EXTENSIVE count-style statistic (a raw count
# of something over the whole queue) trivially cannot be non-increasing in
# general -- a falsification of one is arithmetic, not dynamics.  These
# divide the extensive quantities above by the queue length (or its square,
# for the position-weighted sum) to get real candidates whose falsification
# says something about the dynamics.
# ---------------------------------------------------------------------------


def adjacent_equal_density(queue: Vector) -> float:
    return adjacent_equal_count(queue) / len(queue)


def weighted_equal_density(queue: Vector) -> float:
    n = len(queue)
    return weighted_equal_count(queue) / (n * n)


def zero_density(queue: Vector) -> float:
    return zero_count(queue) / len(queue)


def two_density(queue: Vector) -> float:
    return two_count(queue) / len(queue)


def run_density(queue: Vector) -> float:
    return run_count(queue) / len(queue)


# Candidates that should be NON-INCREASING along every step of every tested
# orbit.  ``two_count``, ``two_density``, and ``run_count``/``run_density``
# are tested through their negation so that every entry in this table shares
# the same "claim: non-increasing" shape; the negation is spelled out in the
# name.
POTENTIAL_CANDIDATES: dict[str, Callable[[Vector], float]] = {
    "adjacent_equal_count": adjacent_equal_count,
    "weighted_equal_count": weighted_equal_count,
    "negative_run_count": lambda q: -run_count(q),
    "symbol_entropy": symbol_entropy,
    "zero_count": zero_count,
    "negative_two_count": lambda q: -two_count(q),
    "action_cayley_distance": action_cayley_distance,
    "adjacent_equal_density": adjacent_equal_density,
    "weighted_equal_density": weighted_equal_density,
    "negative_run_density": lambda q: -run_density(q),
    "zero_density": zero_density,
    "negative_two_density": lambda q: -two_density(q),
}


@dataclass(frozen=True, slots=True)
class Violation:
    tail: int
    start: Vector
    step: int
    before: float
    after: float
    queue_before: Vector
    queue_after: Vector


def find_violation(
    fn: Callable[[Vector], float], orbits
) -> Violation | None:
    for orbit in orbits:
        values = [fn(q) for q in orbit.queues]
        for i in range(len(values) - 1):
            if values[i + 1] > values[i]:
                return Violation(
                    orbit.tail,
                    orbit.start,
                    i,
                    values[i],
                    values[i + 1],
                    orbit.queues[i],
                    orbit.queues[i + 1],
                )
    return None


# ---------------------------------------------------------------------------
# Bounded-above candidate (the second shape named in the task: bounded above
# in a way that forces a contradiction, rather than strictly decreasing).
#
# Pre-registration: define the recurrence gap g(t) = number of steps since
# final_scan_state last equaled 0 (or since orbit start).  CLAIM: g(t) <= 2
# for every step of every legal orbit (motivated by the small hand-sampled
# orbits in the exploratory pass, which alternated final_scan_state between
# 0 and 2 with no gap seen above 1). KILL CONDITION: one orbit step with
# g(t) > 2.
# ---------------------------------------------------------------------------


def recurrence_gaps_to_zero(states: tuple[int, ...]) -> tuple[int, ...]:
    gaps = []
    last = -1
    for index, state in enumerate(states):
        if state == 0:
            last = index
        gaps.append(index - last)
    return tuple(gaps)


RECURRENCE_BOUND = 2


@dataclass(frozen=True, slots=True)
class BoundViolation:
    tail: int
    start: Vector
    step: int
    gap: int
    states: tuple[int, ...]


def find_recurrence_violation(orbits) -> BoundViolation | None:
    for orbit in orbits:
        gaps = recurrence_gaps_to_zero(orbit.states)
        for step, gap in enumerate(gaps):
            if gap > RECURRENCE_BOUND:
                return BoundViolation(
                    orbit.tail, orbit.start, step, gap, orbit.states
                )
    return None


# The smallest falsifying start queue found for each candidate by the
# search at --max-length 11.  Not every candidate is killed by the same
# orbit: negative_run_count and negative_two_count survive on (2, 1, 1) but
# fail on these slightly longer starts.
REGISTERED_STARTS: dict[str, tuple[int, Vector]] = {
    "adjacent_equal_count": (2, (2, 1, 1)),
    "weighted_equal_count": (2, (2, 1, 1)),
    "negative_run_count": (2, (2, 0, 1, 2)),
    "symbol_entropy": (2, (2, 1, 1)),
    "zero_count": (2, (2, 1, 1)),
    "negative_two_count": (2, (2, 0, 2, 2)),
    "action_cayley_distance": (2, (2, 1, 1)),
    "adjacent_equal_density": (2, (2, 1, 1)),
    "weighted_equal_density": (2, (2, 1, 1)),
    "negative_run_density": (2, (2, 1, 1)),
    "zero_density": (2, (2, 1, 1)),
    "negative_two_density": (2, (2, 1, 1)),
}


def registered_witnesses() -> dict[str, Violation]:
    """Hardcoded regression witnesses, independent of the live search below.

    Keeping these literal makes this file a standalone regression check
    even if the search parameters above are ever changed.
    """

    witnesses = {}
    for name, fn in POTENTIAL_CANDIDATES.items():
        tail, start = REGISTERED_STARTS[name]
        orbit = run_orbit(start, tail, 4)
        violation = find_violation(fn, [orbit])
        if violation is not None:
            witnesses[name] = violation
    return witnesses


# ---------------------------------------------------------------------------
# Neutral-block probe: evaluate the density candidates directly on the
# no-go theorem's own R^0_k/R^1_k (tail 2) and S^0_k/S^1_k (tail 3) pairs,
# which are exactly the two queues shown in
# RESULTS-QUEUE-WINDOW-PHASE-NO-GO.md to share every fixed-radius window
# statistic yet be dynamically distinguishable.  This checks section 5's
# claim that the same neutral-block mechanism which defeats the finite
# quotients also shows up in these densities, rather than asserting it
# without evidence.
# ---------------------------------------------------------------------------


def neutral_block_density_report(radii=(1, 3, 5, 9, 15)) -> list[str]:
    from constant_tail_queue_window_phase_no_go import (
        tail_two_pair,
        tail_three_pair,
    )

    lines = []
    for radius in radii:
        k2, left2, right2 = tail_two_pair(radius)
        left_density = adjacent_equal_density(left2)
        right_density = adjacent_equal_density(right2)
        lines.append(
            f"tail=2 k={k2}: adjacent_equal_density "
            f"00-block={left_density:.4f} 11-block={right_density:.4f} "
            f"(differ={left_density != right_density})"
        )
        k3, left3, right3 = tail_three_pair(radius)
        left_density3 = adjacent_equal_density(left3[1:])
        right_density3 = adjacent_equal_density(right3[1:])
        lines.append(
            f"tail=3 k={k3}: adjacent_equal_density "
            f"00-block={left_density3:.4f} 11-block={right_density3:.4f} "
            f"(differ={left_density3 != right_density3})"
        )
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-length", type=int, default=11)
    parser.add_argument("--orbit-cap", type=int, default=15)
    args = parser.parse_args()
    if args.max_length < 1 or args.orbit_cap < 1:
        parser.error("both bounds must be positive")

    orbits = list(all_orbits(args.max_length, args.orbit_cap))
    print(f"orbits tested: {len(orbits)} (max start length {args.max_length})")

    survivors = []
    for name, fn in POTENTIAL_CANDIDATES.items():
        violation = find_violation(fn, orbits)
        if violation is None:
            survivors.append(name)
            print(f"{name}: NO VIOLATION FOUND in searched space")
            continue
        print(
            f"{name}: FALSIFIED "
            f"tail={violation.tail} start={violation.start} "
            f"step={violation.step} "
            f"{violation.before} -> {violation.after} "
            f"({violation.queue_before} -> {violation.queue_after})"
        )

    bound_violation = find_recurrence_violation(orbits)
    if bound_violation is None:
        print(
            f"recurrence_gap_to_zero_state: NO VIOLATION of bound "
            f"<= {RECURRENCE_BOUND} FOUND in searched space"
        )
    else:
        print(
            "recurrence_gap_to_zero_state: FALSIFIED "
            f"tail={bound_violation.tail} start={bound_violation.start} "
            f"step={bound_violation.step} gap={bound_violation.gap} "
            f"(bound was <= {RECURRENCE_BOUND}) states={bound_violation.states}"
        )

    print("neutral-block density probe (R^0_k/R^1_k, S^0_k/S^1_k):")
    for line in neutral_block_density_report():
        print(f"  {line}")

    # Regression check: the published witness orbit start=(2,1,1), tail=2
    # falsifies every candidate above within its first two steps,
    # independent of the search bound used above.
    hardcoded = registered_witnesses()
    assert set(hardcoded) == set(POTENTIAL_CANDIDATES)
    assert hardcoded["adjacent_equal_count"] == Violation(
        2, (2, 1, 1), 1, 0, 1, (2, 1, 2, 1), (2, 1, 1, 0, 2)
    )
    assert hardcoded["symbol_entropy"].tail == 2
    assert hardcoded["symbol_entropy"].start == (2, 1, 1)
    assert hardcoded["symbol_entropy"].step == 0
    assert hardcoded["action_cayley_distance"] == Violation(
        2, (2, 1, 1), 0, 0, 2, (2, 1, 1), (2, 1, 2, 1)
    )
    assert hardcoded["negative_run_count"].start == (2, 0, 1, 2)
    assert hardcoded["negative_run_count"].step == 1
    assert hardcoded["negative_two_count"].start == (2, 0, 2, 2)
    assert hardcoded["negative_two_count"].step == 0
    assert hardcoded["adjacent_equal_density"].start == (2, 1, 1)
    assert hardcoded["adjacent_equal_density"].step == 1
    assert hardcoded["zero_density"].start == (2, 1, 1)
    assert hardcoded["zero_density"].step == 1

    recurrence_orbit = run_orbit((2, 0, 0, 1, 2, 1, 0, 2, 0, 1, 2), 2, 8)
    recurrence_witness = find_recurrence_violation([recurrence_orbit])
    assert recurrence_witness is not None
    assert recurrence_witness.step == 2
    assert recurrence_witness.gap == 3
    # The same orbit continues to a larger gap of 5 later (states
    # (2,2,2,2,2,0,2,0), gaps (1,2,3,4,5,0,1,0)); find_recurrence_violation
    # reports the first violation, not the largest.
    assert max(recurrence_gaps_to_zero(recurrence_orbit.states)) == 5

    if survivors:
        print(f"candidates with no violation in this search: {survivors}")
        print(
            "NOTE: absence of a violation in a bounded search is not an "
            "all-length proof; see the results doc."
        )
    else:
        print("all candidates falsified: PASS (clean negative result)")


if __name__ == "__main__":
    main()
