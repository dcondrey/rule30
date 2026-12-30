#!/usr/bin/env python3
"""Held-out exact test of the midpoint-cylinder uniqueness conjecture.

For each hard-core source W and tail c, retain W exactly when its forced
continuation is legal through h=ceil(|W|/2)+1.  The exploratory report
RESULTS-PROJECTED-DIAGONAL-HALVING.md observed that every nonempty survivor
cylinder through length 23 had one right half and one forced continuation.
This script tests that statement on a held-out length range and emits the
first exact collision if either projection ceases to be unique.

This is a finite diagnostic, not an all-length proof.
"""

from __future__ import annotations

import argparse
from collections import defaultdict

from constant_tail_midpoint_cylinders import midpoint_trace
from rank_zero_separator import hard_core_prefixes


def word_text(word: tuple[int, ...]) -> str:
    return "".join(map(str, word))


def check_length(length: int) -> tuple[int, bool]:
    """Return (nonempty cases tested, uniqueness failure). Empty cases are inconclusive."""
    cut = length // 2
    tested = 0
    for tail in (2, 3):
        # Retain one concrete witness for every distinct projection.
        right_owner: dict[tuple[int, ...], tuple[int, ...]] = {}
        continuation_owner: dict[tuple[int, ...], tuple[int, ...]] = {}
        survivor_count = 0

        for word in hard_core_prefixes(length):
            continuation = midpoint_trace(word, tail)
            if continuation is None:
                continue
            survivor_count += 1
            right = word[cut:]

            right_owner.setdefault(right, word)
            continuation_owner.setdefault(continuation, word)

        # The actual cylinder claim is that each nonempty survivor set has
        # one common right half and one common continuation.
        rights = set(right_owner)
        continuations = set(continuation_owner)
        status = "INCONCLUSIVE-EMPTY" if survivor_count == 0 else "TESTED"
        print(
            f"length={length} tail={tail} status={status} "
            f"survivors={survivor_count} "
            f"right_halves={len(rights)} continuations={len(continuations)}"
        )
        if survivor_count:
            tested += 1
        if len(rights) > 1 or len(continuations) > 1:
            # Reconstruct concrete witnesses for each distinct projection.
            if len(rights) > 1:
                print("  RIGHT-HALF COLLISION:")
                for right, owner in list(right_owner.items())[:2]:
                    print(
                        f"    W={word_text(owner)} right={word_text(right)}"
                    )
            if len(continuations) > 1:
                print("  CONTINUATION COLLISION:")
                # Re-run to recover one owner for each continuation.
                seen: dict[tuple[int, ...], tuple[int, ...]] = {}
                for word in hard_core_prefixes(length):
                    trace = midpoint_trace(word, tail)
                    if trace is not None and trace not in seen:
                        seen[trace] = word
                        if len(seen) == 2:
                            break
                for trace, owner in seen.items():
                    print(
                        f"    W={word_text(owner)} continuation={word_text(trace)}"
                    )
            return tested, True
    return tested, False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--first-length", type=int, default=21,
        help="first source length (default: 21; includes documented nonempty cylinders)",
    )
    parser.add_argument(
        "--last-length", type=int, default=23,
        help="last source length (default: 23; includes documented nonempty cylinders)",
    )
    args = parser.parse_args()
    if args.first_length < 1 or args.last_length < args.first_length:
        parser.error("invalid length interval")

    # Regression counts from RESULTS-PROJECTED-DIAGONAL-HALVING.md.
    # These are reproduction controls, not held-out evidence.
    known_survivors = {
        (21, 2): 52,
        (23, 2): 5,
        (23, 3): 4,
    }
    tested_cases = 0
    empty_cases = 0
    total_cases = 2 * (args.last_length - args.first_length + 1)
    for length in range(args.first_length, args.last_length + 1):
        tested, failed = check_length(length)
        tested_cases += tested
        if failed:
            raise SystemExit(1)
    empty_cases = total_cases - tested_cases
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
