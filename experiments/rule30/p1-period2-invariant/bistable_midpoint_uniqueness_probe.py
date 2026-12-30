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


def check_length(length: int) -> bool:
    cut = length // 2
    for tail in (2, 3):
        # A projection value maps to the first full source witnessing it.
        right_owner: dict[tuple[int, ...], tuple[int, ...]] = {}
        continuation_owner: dict[tuple[int, ...], tuple[int, ...]] = {}
        survivor_count = 0

        for word in hard_core_prefixes(length):
            continuation = midpoint_trace(word, tail)
            if continuation is None:
                continue
            survivor_count += 1
            right = word[cut:]

            prior = right_owner.get(right)
            if prior is None:
                right_owner[right] = word
            elif prior[:cut] != word[:cut]:
                # Multiple left halves with the same right half are fine.
                # The conjecture is uniqueness of the right-half VALUE,
                # not injectivity of the projection.
                pass

            prior = continuation_owner.get(continuation)
            if prior is None:
                continuation_owner[continuation] = word
            elif continuation != midpoint_trace(prior, tail):
                raise AssertionError("internal inconsistency in continuation map")

        # The actual cylinder claim is that each nonempty survivor set has
        # one common right half and one common continuation.
        rights = set(right_owner)
        continuations = set(continuation_owner)
        print(
            f"length={length} tail={tail} survivors={survivor_count} "
            f"right_halves={len(rights)} continuations={len(continuations)}"
        )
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
            return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--first-length", type=int, default=24)
    parser.add_argument("--last-length", type=int, default=26)
    args = parser.parse_args()
    if args.first_length < 1 or args.last_length < args.first_length:
        parser.error("invalid length interval")

    for length in range(args.first_length, args.last_length + 1):
        if not check_length(length):
            raise SystemExit(1)
    print("PASS: midpoint uniqueness holds on the requested finite range")


if __name__ == "__main__":
    main()
