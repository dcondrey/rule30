#!/usr/bin/env python3
"""Build the actual syntactic (Myhill-Nerode) congruence for interior queue
blocks, instead of assuming the total D8 word action is the right quotient.

Context (see RESULTS-QUEUE-WINDOW-PHASE-NO-GO.md, read in full before this
file). The no-go proof shows that two distinct interior blocks 00 and 11
have the SAME total D8 action (both h_0 and h_1 are involutions, so both
square to the identity) yet are NOT interchangeable: substituting one for
the other in an otherwise-identical legal queue produces a different
successor queue, and that difference is detectable one queue_step later.

Mechanism identified here (not restated in the no-go doc, which only needed
the D8-collision instance): the reason equal-D8-action blocks can still be
distinguished is that ``queue_step`` does not summarize a block down to its
final scan state.  It re-emits the ENTIRE intermediate scan trace, position
by position, as literal entries of the successor queue
(``QueueStep.queue = tuple(scan) + (BOUNDARY[endpoint],)`` in
constant_tail_queue.py). So the correct right-congruence for "w and w' are
interchangeable in every legal context, forever" is not

    same final state reached from every entering state           (= D8 element)

but the strictly finer

    same FULL intermediate trace reached from every entering state.

Because a common prefix before the block and a common suffix after it are
scanned identically whenever the entering/exit states already agree, the two
successor queues can only differ inside the block's own window. So the
finer congruence above is exactly the question of whether two blocks can be
told apart AT ALL by any legal completion -- no enumeration of literal
contexts is needed, only the map (entering state -> full trace).

This script computes, for interior blocks over the normalized alphabet
{0,1,2} (queue entries are collapsed 3->1 by SYMBOL_QUOTIENT before scanning,
matching constant_tail_queue.normalize_queue) respecting the invariant-SFT
forbidden factors 20, 22, 011 (constant_tail_queue.NORMALIZED_FORBIDDEN):

  sig_B(w) -- the OLD, already-refuted quotient: for each of the 4 possible
              entering scan states, only the FINAL state reached. This is
              exactly the total D8 action (same information, restated
              pointwise instead of as a group element).

  sig_A(w) -- the CANDIDATE right congruence: for each of the 4 possible
              entering scan states, the FULL tuple of intermediate states
              (the literal trace re-emitted into the successor queue).

sig_A refines sig_B by construction (equal traces imply equal final states).
The open question is whether #classes(sig_A) as a function of block length L
ever falls below the total legal-word count and then STABILIZES (a genuine
bounded quotient beyond D8), or whether sig_A stays injective for every
tested L (i.e. the trace-congruence collapses to nothing -- literal identity
of blocks -- which would be a one-shot proof that no bounded local quotient
of the one-row queue transition can ever work, matching in spirit the
no-go's conclusion but for ANY finite-state summary, not just D8).

Pre-registration (fixed before running any cell below):
  - "Stabilizes" means: #classes(sig_A, L) is STRICTLY LESS than the number
    of legal length-L words for at least one tested L, AND the class count
    stops growing (repeats the same value, or grows sublinearly while the
    word count keeps growing exponentially) for three consecutive L values.
  - Kill condition for "a bounded quotient exists": #classes(sig_A, L) grows
    at the same rate as the legal-word count for every tested L, i.e.
    sig_A never merges two distinct legal words at any tested length. This
    is a real kill condition -- it fires the moment the two counts are
    observed equal at every L, and it is falsifiable by a single merged
    pair at any length.
  - Kill condition for "sig_A is trivial (no compression, ever)": a single
    observed merge (two distinct words, same sig_A) at ANY tested L falsifies
    triviality outright.
  - sig_B is run purely as a validation baseline: it must reproduce the
    known D8 collapse (a small, quickly-plateauing class count, and must
    place 00 and 11 in the same class at L=2) or the harness itself is
    broken and nothing else in this file is trustworthy.
  - Cheapest version first: L=1..4 by hand-checkable brute force, then scale
    L upward only while the legal-word count stays small enough to enumerate
    exhaustively (no sampling -- this is an exact combinatorial count, a
    tolerance would make the class-count comparison unfalsifiable, cf.
    RESULTS-DISTINCT-CONTINUATION-COUNT.md's "do not attach tolerances to
    exact integer-valued predictions" rule).

Reproduction:
    PYTHONDONTWRITEBYTECODE=1 python3 \
      experiments/rule30/p1-period2-invariant/syntactic_monoid_quotient.py \
      --max-length 14
"""

from __future__ import annotations

import argparse
from itertools import product

from constant_tail_queue import NORMALIZED_FORBIDDEN
from peel_lift_monoid import QUEUE_INPUT_ACTIONS

Vector = tuple[int, ...]

ALPHABET = (0, 1, 2)
STATES = (0, 1, 2, 3)


def avoids_forbidden(word: Vector) -> bool:
    """Reject a block containing any of the invariant-SFT forbidden factors
    (20, 22, 011) as an internal factor. Matches
    constant_tail_queue_window_phase_no_go.avoids_invariant_factors, applied
    here to a bare interior block rather than a full normalized queue."""

    return all(
        tuple(word[index : index + len(factor)]) != factor
        for factor in NORMALIZED_FORBIDDEN
        for index in range(len(word) - len(factor) + 1)
    )


def legal_words(length: int) -> list[Vector]:
    return [
        word
        for word in product(ALPHABET, repeat=length)
        if avoids_forbidden(word)
    ]


def full_trace(entering: int, word: Vector) -> Vector:
    """The literal sequence of intermediate scan states, one per symbol of
    ``word``, starting from ``entering``. This is exactly what queue_step
    re-emits verbatim into the successor queue at these positions."""

    state = entering
    trace = []
    for symbol in word:
        state = QUEUE_INPUT_ACTIONS[symbol][state]
        trace.append(state)
    return tuple(trace)


def sig_A(word: Vector) -> tuple[Vector, ...]:
    return tuple(full_trace(q, word) for q in STATES)


def sig_B(word: Vector) -> tuple[int, ...]:
    return tuple(full_trace(q, word)[-1] for q in STATES)


def classes(words: list[Vector], sig) -> dict:
    groups: dict = {}
    for word in words:
        groups.setdefault(sig(word), []).append(word)
    return groups


def report(max_length: int) -> None:
    print(f"{'L':>3} {'#legal':>8} {'#classes_A':>11} {'#classes_B':>11} "
          f"{'A stable?':>10} {'sample A-merge':>30}")
    prev_a = None
    stable_run = 0
    for length in range(1, max_length + 1):
        words = legal_words(length)
        groups_a = classes(words, sig_A)
        groups_b = classes(words, sig_B)
        na, nb = len(groups_a), len(groups_b)
        merged = [g for g in groups_a.values() if len(g) > 1]
        sample = merged[0] if merged else ()
        if prev_a is not None and na == prev_a and na < len(words):
            stable_run += 1
        else:
            stable_run = 0 if na == len(words) else 1
        prev_a = na
        print(
            f"{length:>3} {len(words):>8} {na:>11} {nb:>11} "
            f"{stable_run:>10} {str(sample):>30}"
        )


def check_00_11_collide_under_B_not_A() -> None:
    """Regression check reproducing the no-go's exact instance."""

    assert avoids_forbidden((0, 0))
    assert avoids_forbidden((1, 1))
    assert sig_B((0, 0)) == sig_B((1, 1)), "expected D8 collision at L=2"
    assert sig_A((0, 0)) != sig_A((1, 1)), (
        "expected the trace congruence to separate 00 from 11"
    )
    # Exact values quoted in the no-go doc section 2: entering state 1 gives
    # scan(00)=11 (trace (1,1)), scan(11)=21 (trace (2,1)).
    assert full_trace(1, (0, 0)) == (1, 1)
    assert full_trace(1, (1, 1)) == (2, 1)
    # entering state 3: doc displays scan(00)=21, scan(11)=01, but the doc's
    # display applies its OWN normalization q(3)=1 to the second digit (see
    # "Writing q(3)=1 ... leaving 0,1,2 fixed" in the no-go doc, section 2).
    # The raw (unnormalized) trace values are (2,3) and (0,3); q(3)=1 turns
    # the trailing 3 into the displayed 1 in both cases, matching "21"/"01".
    assert full_trace(3, (0, 0)) == (2, 3)
    assert full_trace(3, (1, 1)) == (0, 3)
    normalize_display = (0, 1, 2, 1)
    assert tuple(normalize_display[s] for s in full_trace(3, (0, 0))) == (2, 1)
    assert tuple(normalize_display[s] for s in full_trace(3, (1, 1))) == (0, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-length", type=int, default=14)
    args = parser.parse_args()

    check_00_11_collide_under_B_not_A()
    print("Regression check (00 vs 11, matches RESULTS-QUEUE-WINDOW-PHASE-"
          "NO-GO.md section 2): PASS\n")
    report(args.max_length)


if __name__ == "__main__":
    main()
