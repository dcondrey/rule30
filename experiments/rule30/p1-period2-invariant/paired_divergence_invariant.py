#!/usr/bin/env python3
"""Test a paired/relative invariant across the queue-window-phase no-go.

``RESULTS-QUEUE-WINDOW-PHASE-NO-GO.md`` proves that no fixed-radius end
window, augmented by queue length, endpoint/event data, and the exact total
``D8`` word action, is a transition congruence for a SINGLE legal invariant
queue.  The counterexample pairs two queues differing only in one interior
neutral block (``00`` vs ``11``, both mapping to the identity in ``D8``) and
shows the successor queues still agree on the window but disagree on the
total action.

This experiment does not touch that theorem.  It asks a different question:
run the two queues of a no-go counterexample pair FORWARD, in lockstep,
through the real (unsummarized) sequential scan for many further rounds of
the deterministic queue-growth cocycle, and ask whether the PAIR's
divergence -- where the two normalized queues first and last differ, and how
wide that differing region is -- obeys a finite law: does the interior
difference stay confined to a bounded number of distinct local patterns of
bounded width as the run continues and as the family parameter ``k`` grows,
or does it grow without bound.

Exact scan semantics are reused unmodified from ``constant_tail_queue.py``
(``queue_step``, ``normalize_queue``) and the no-go counterexample families
are reused unmodified from ``constant_tail_queue_window_phase_no_go.py``
(``tail_two_pair``, ``tail_three_pair``, ``word_action``).  Nothing about the
scan or the families is reinvented here.

See ``RESULTS-PAIRED-DIVERGENCE-INVARIANT.md`` for the pre-registration, the
kill condition, and the findings.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, field

from constant_tail_queue import normalize_queue, queue_step
from constant_tail_queue_window_phase_no_go import (
    tail_two_pair,
    tail_three_pair,
    word_action,
)
from peel_lift_monoid import LIFT_GENERATORS

Vector = tuple[int, ...]


@dataclass(frozen=True, slots=True)
class RoundRecord:
    round_index: int
    alive_left: bool
    alive_right: bool
    endpoint_left: int | None
    endpoint_right: int | None
    state_left: int | None
    state_right: int | None
    merged: bool
    first_diff: int | None
    last_diff: int | None
    width: int | None
    left_window: Vector | None
    right_window: Vector | None


@dataclass
class PairRun:
    tail: int
    k: int
    length0: int
    rounds: list[RoundRecord] = field(default_factory=list)
    death_round: int | None = None  # first round where either side dies
    max_width: int = 0
    ever_merged_after_diverging: bool = False
    diverged_at_least_once: bool = False


def diff_span(left: Vector, right: Vector) -> tuple[int | None, int | None]:
    """Return (first, last) index where two equal-length vectors differ."""

    assert len(left) == len(right)
    first = None
    last = None
    for index, (a, b) in enumerate(zip(left, right)):
        if a != b:
            if first is None:
                first = index
            last = index
    return first, last


def run_pair(tail: int, k: int, rounds: int) -> PairRun:
    if tail == 2:
        k, left0, right0 = tail_two_pair(k)
    elif tail == 3:
        k, left0, right0 = tail_three_pair(k)
    else:
        raise ValueError("tail must be 2 or 3")

    left = normalize_queue(left0, tail)
    right = normalize_queue(right0, tail)
    assert left != right  # the pair must start genuinely distinct
    run = PairRun(tail=tail, k=k, length0=len(left))

    for round_index in range(rounds):
        step_left = queue_step(left, tail)
        step_right = queue_step(right, tail)
        alive_left = step_left is not None
        alive_right = step_right is not None
        if not (alive_left and alive_right):
            run.rounds.append(
                RoundRecord(
                    round_index=round_index,
                    alive_left=alive_left,
                    alive_right=alive_right,
                    endpoint_left=step_left.endpoint if step_left else None,
                    endpoint_right=step_right.endpoint if step_right else None,
                    state_left=step_left.final_scan_state if step_left else None,
                    state_right=step_right.final_scan_state if step_right else None,
                    merged=False,
                    first_diff=None,
                    last_diff=None,
                    width=None,
                    left_window=None,
                    right_window=None,
                )
            )
            run.death_round = round_index
            break

        next_left = normalize_queue(step_left.queue, tail)
        next_right = normalize_queue(step_right.queue, tail)
        assert len(next_left) == len(next_right)

        first, last = diff_span(next_left, next_right)
        merged = first is None
        if not merged:
            run.diverged_at_least_once = True
            width = last - first + 1
            run.max_width = max(run.max_width, width)
            left_window = next_left[first : last + 1]
            right_window = next_right[first : last + 1]
        else:
            width = 0
            left_window = ()
            right_window = ()
            if run.diverged_at_least_once:
                run.ever_merged_after_diverging = True

        run.rounds.append(
            RoundRecord(
                round_index=round_index,
                alive_left=True,
                alive_right=True,
                endpoint_left=step_left.endpoint,
                endpoint_right=step_right.endpoint,
                state_left=step_left.final_scan_state,
                state_right=step_right.final_scan_state,
                merged=merged,
                first_diff=first,
                last_diff=last,
                width=width,
                left_window=left_window,
                right_window=right_window,
            )
        )
        left, right = next_left, next_right

    return run


NORMALIZED_FORBIDDEN = ((2, 0), (2, 2), (0, 1, 1))


def avoids_invariant_factors(word: Vector) -> bool:
    return all(
        tuple(word[index : index + len(factor)]) != factor
        for factor in NORMALIZED_FORBIDDEN
        for index in range(len(word) - len(factor) + 1)
    )


def state_after(state: int, symbols: Vector) -> int:
    for symbol in symbols:
        state = LIFT_GENERATORS[state][symbol]
    return state


def double_swap_word(k1: int, k2: int, k3: int, flip1: bool, flip2: bool) -> Vector:
    """Build a tail-2 word with two independent interior 00/11 swap sites.

    Shape: ``2 1^k1 <b1> 2 1^k2 <b2> 2 1^k3`` where each ``b`` is ``00`` or
    ``11`` chosen independently.  ``k1`` odd puts the entering scan state at
    site 1 at 1 (first row of eq. 3 of the no-go doc), exactly as in the
    doc's own family, and the block choice there is exit-invariant (both
    exit at 1).  Site 2's entering state depends on ``k2`` and is NOT
    constrained to be odd here -- callers must independently verify (via
    ``state_after``) that it lands on 1 or 3, the only two states for which
    eq. 3 makes the 00/11 choice exit-invariant, before treating a triple as
    a genuine second neutral-swap site.  This is the doc's single-site shape
    repeated twice back to back, not a new family -- every word built here is
    still checked for legality and hard-core extension before use, never
    assumed.
    """

    b1 = (0, 0) if not flip1 else (1, 1)
    b2 = (0, 0) if not flip2 else (1, 1)
    return (2,) + (1,) * k1 + b1 + (2,) + (1,) * k2 + b2 + (2,) + (1,) * k3


def site2_entering_state(k1: int, k2: int) -> int:
    """Scan state entering site 2 of ``double_swap_word(k1, k2, ...)``."""

    prefix = (1,) * k1 + (0, 0) + (2,) + (1,) * k2
    return state_after(2, prefix)


def find_valid_double_swap_triples(
    k1_values: tuple[int, ...], k2_max: int, k3_max: int
) -> list[tuple[int, int, int]]:
    """Search for (k1, k2, k3) where site 2 is a genuine neutral-swap site
    (entering state 1 or 3) and the base (00, 00) word survives one further
    hard-core queue_step.  Nothing here is asserted without this check: many
    (k1, k2, k3) combinations either put site 2 at an entering state where
    00/11 are not exit-invariant, or produce a word that is already mortal
    (queue_step returns None), and both are excluded rather than forced.
    """

    triples = []
    for k1 in k1_values:
        for k2 in range(1, k2_max + 1):
            if site2_entering_state(k1, k2) not in (1, 3):
                continue
            for k3 in range(1, k3_max + 1):
                word = double_swap_word(k1, k2, k3, False, False)
                assert avoids_invariant_factors(word)
                nq = normalize_queue(word, 2)
                if queue_step(nq, 2) is not None:
                    triples.append((k1, k2, k3))
    return triples


def build_double_swap_quadruple(
    k1: int, k2: int, k3: int
) -> dict[tuple[bool, bool], Vector]:
    """Return the four (flip1, flip2) legal tail-2 double-swap words.

    Verifies, rather than assumes, that all four are legal (avoid the three
    forbidden factors), end in a hard-core-eligible symbol, and that site 2's
    entering state is genuinely 1 or 3.
    """

    assert site2_entering_state(k1, k2) in (1, 3)
    words = {}
    for flip1 in (False, True):
        for flip2 in (False, True):
            word = double_swap_word(k1, k2, k3, flip1, flip2)
            assert avoids_invariant_factors(word)
            assert word[-1] in (1, 2)
            words[(flip1, flip2)] = word
    return words


def run_pair_from_words(
    tail: int, left0: Vector, right0: Vector, rounds: int
) -> PairRun:
    """Same forward evolution as run_pair, but starting from given words."""

    left = normalize_queue(left0, tail)
    right = normalize_queue(right0, tail)
    run = PairRun(tail=tail, k=-1, length0=len(left))
    if left == right:
        run.rounds.append(
            RoundRecord(0, True, True, None, None, None, None, True, None, None, 0, (), ())
        )
        return run

    for round_index in range(rounds):
        step_left = queue_step(left, tail)
        step_right = queue_step(right, tail)
        if step_left is None or step_right is None:
            run.death_round = round_index
            break
        next_left = normalize_queue(step_left.queue, tail)
        next_right = normalize_queue(step_right.queue, tail)
        first, last = diff_span(next_left, next_right)
        merged = first is None
        if not merged:
            run.diverged_at_least_once = True
            width = last - first + 1
            run.max_width = max(run.max_width, width)
        else:
            width = 0
            if run.diverged_at_least_once:
                run.ever_merged_after_diverging = True
        run.rounds.append(
            RoundRecord(
                round_index, True, True,
                step_left.endpoint, step_right.endpoint,
                step_left.final_scan_state, step_right.final_scan_state,
                merged, first, last, width,
                next_left[first:last + 1] if not merged else (),
                next_right[first:last + 1] if not merged else (),
            )
        )
        left, right = next_left, next_right
    return run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-k", type=int, default=41)
    parser.add_argument("--k-step", type=int, default=4)
    parser.add_argument("--rounds", type=int, default=80)
    args = parser.parse_args()

    print("=== single-swap pairs, forward-evolved ===")
    overall_max_width = 0
    overall_any_merge = False
    for tail in (2, 3):
        for k in range(1, args.max_k + 1, args.k_step):
            run = run_pair(tail, k, args.rounds)
            overall_max_width = max(overall_max_width, run.max_width)
            overall_any_merge = overall_any_merge or run.ever_merged_after_diverging
            diverged_rounds = sum(
                1 for r in run.rounds if r.width and r.width > 0
            )
            print(
                f"tail={tail} k={run.k:3d} length0={run.length0:3d} "
                f"death_round={run.death_round} "
                f"max_width={run.max_width} diverged_rounds={diverged_rounds} "
                f"ever_remerged={run.ever_merged_after_diverging}"
            )

    print()
    print("=== double-swap (two interior sites, tail=2 only), forward-evolved ===")
    triples = find_valid_double_swap_triples(
        tuple(range(1, 16, 2)), k2_max=16, k3_max=16
    )
    print(f"valid (k1,k2,k3) double-swap triples found: {len(triples)}")
    double_max_width = 0
    double_any_merge = False
    # A representative, not exhaustive, sample: smallest k3 per (k1, k2).
    seen_k1k2 = set()
    sample = []
    for k1, k2, k3 in triples:
        if (k1, k2) in seen_k1k2:
            continue
        seen_k1k2.add((k1, k2))
        sample.append((k1, k2, k3))
    for k1, k2, k3 in sample[:24]:
        quad = build_double_swap_quadruple(k1, k2, k3)
        base = quad[(False, False)]
        for combo in ((False, True), (True, False), (True, True)):
            run = run_pair_from_words(2, base, quad[combo], args.rounds)
            double_max_width = max(double_max_width, run.max_width)
            double_any_merge = double_any_merge or run.ever_merged_after_diverging
            print(
                f"k1={k1:2d} k2={k2:2d} k3={k3:2d} flip={combo} "
                f"death_round={run.death_round} max_width={run.max_width} "
                f"ever_remerged={run.ever_merged_after_diverging}"
            )

    print()
    print(f"single-swap overall max divergence width observed: {overall_max_width}")
    print(f"single-swap any pair fully re-merged after diverging: {overall_any_merge}")
    print(f"double-swap overall max divergence width observed: {double_max_width}")
    print(f"double-swap any pair fully re-merged after diverging: {double_any_merge}")


if __name__ == "__main__":
    main()
