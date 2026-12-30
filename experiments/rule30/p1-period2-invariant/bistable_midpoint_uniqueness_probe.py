#!/usr/bin/env python3
"""Reproduce and regression-check the documented midpoint cylinders.

The default range 21..23 is NOT held out: it contains the previously
reported nonempty cylinders at (21,2), (23,2), and (23,3).  The exact
survivor counts, common right halves, and common forced continuations for
those cells are frozen below as regression expectations.

For every requested (length, tail), this script independently enumerates
all hard-core source words and checks the two projections of the survivor
set. Empty survivor sets are explicitly inconclusive for midpoint rigidity.
Unregistered nonempty cells are tested for uniqueness but have no frozen
count expectation.

This is finite evidence, not an all-length proof.
"""

from __future__ import annotations

import argparse

from constant_tail_midpoint_cylinders import midpoint_trace
from rank_zero_separator import hard_core_prefixes


# Transcribed from RESULTS-PROJECTED-DIAGONAL-HALVING.md, section 5a.
# Values are (survivor count, unique right half, unique forced continuation).
DOCUMENTED_CYLINDERS = {
    (21, 2): (52, "22221212122", "221221222222"),
    (23, 2): (5, "222212222212", "1221222221222"),
    (23, 3): (4, "222221221212", "2222222122121"),
}


def word_text(word: tuple[int, ...]) -> str:
    return "".join(map(str, word))


def check_length(length: int) -> tuple[int, int]:
    """Return (nonempty cases tested, empty cases). Raise on a counterexample."""
    tested = 0
    empty = 0
    for tail in (2, 3):
        right_owner: dict[tuple[int, ...], tuple[int, ...]] = {}
        continuation_owner: dict[tuple[int, ...], tuple[int, ...]] = {}
        survivor_count = 0
        cut = length // 2

        for word in hard_core_prefixes(length):
            continuation = midpoint_trace(word, tail)
            if continuation is None:
                continue
            survivor_count += 1
            right = word[cut:]
            right_owner.setdefault(right, word)
            continuation_owner.setdefault(continuation, word)

        rights = set(right_owner)
        continuations = set(continuation_owner)
        status = "INCONCLUSIVE-EMPTY" if survivor_count == 0 else "TESTED"
        print(
            f"length={length} tail={tail} status={status} "
            f"survivors={survivor_count} "
            f"right_halves={len(rights)} continuations={len(continuations)}"
        )

        if survivor_count == 0:
            empty += 1
        else:
            tested += 1

        if len(rights) > 1:
            print("  RIGHT-HALF COLLISION:")
            for right, owner in list(right_owner.items())[:2]:
                print(f"    W={word_text(owner)} right={word_text(right)}")
            raise SystemExit(1)

        if len(continuations) > 1:
            print("  CONTINUATION COLLISION:")
            for trace, owner in list(continuation_owner.items())[:2]:
                print(
                    f"    W={word_text(owner)} continuation={word_text(trace)}"
                )
            raise SystemExit(1)

        expected = DOCUMENTED_CYLINDERS.get((length, tail))
        if expected is not None:
            expected_count, expected_right, expected_trace = expected
            actual_right = word_text(next(iter(rights))) if rights else ""
            actual_trace = (
                word_text(next(iter(continuations))) if continuations else ""
            )
            actual = (survivor_count, actual_right, actual_trace)
            if actual != expected:
                print(
                    "  REGRESSION MISMATCH: "
                    f"expected={expected} actual={actual}"
                )
                raise SystemExit(1)
            print("  DOCUMENTED-CYLINDER REGRESSION: PASS")

    return tested, empty


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--first-length", type=int, default=21,
        help="first source length (default: 21)",
    )
    parser.add_argument(
        "--last-length", type=int, default=23,
        help="last source length (default: 23)",
    )
    args = parser.parse_args()
    if args.first_length < 1 or args.last_length < args.first_length:
        parser.error("invalid length interval")

    tested_cases = 0
    empty_cases = 0
    total_cases = 2 * (args.last_length - args.first_length + 1)
    for length in range(args.first_length, args.last_length + 1):
        tested, empty = check_length(length)
        tested_cases += tested
        empty_cases += empty

    print(
        f"SUMMARY: nonempty_cases_tested={tested_cases} "
        f"empty_cases_inconclusive={empty_cases}"
    )
    if tested_cases == 0:
        print("INCONCLUSIVE: no nonempty survivor cylinder; uniqueness was not tested")
        raise SystemExit(2)
    if empty_cases:
        print(
            "PARTIAL PASS: uniqueness held in every nonempty case; "
            "empty cases remain inconclusive"
        )
    else:
        print("PASS: midpoint uniqueness holds on every requested nonempty case")


if __name__ == "__main__":
    main()
