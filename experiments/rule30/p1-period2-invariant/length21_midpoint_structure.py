#!/usr/bin/env python3
"""Dissect the nonempty length-21, tail-2 midpoint survivor cylinder.

This is a targeted structural diagnostic, not a proof.  It freezes the
published 52-survivor cylinder and reports the residual left-prefix language
and its smaller-scale survival statistics.
"""

from __future__ import annotations

from collections import Counter

from constant_tail_midpoint_cylinders import midpoint_trace
from constant_tail_halving_recurrence import survival
from rank_zero_separator import hard_core_prefixes


LENGTH = 21
TAIL = 2
EXPECTED_RIGHT = "22221212122"
EXPECTED_CONTINUATION = "221221222222"
EXPECTED_SURVIVORS = 52


def show(word: tuple[int, ...]) -> str:
    return "".join(map(str, word))


def main() -> None:
    cut = LENGTH // 2
    survivors: list[tuple[int, ...]] = []
    traces: set[tuple[int, ...]] = set()

    for word in hard_core_prefixes(LENGTH):
        trace = midpoint_trace(word, TAIL)
        if trace is not None:
            survivors.append(word)
            traces.add(trace)

    rights = {word[cut:] for word in survivors}
    assert len(survivors) == EXPECTED_SURVIVORS, len(survivors)
    assert rights == {tuple(map(int, EXPECTED_RIGHT))}
    assert traces == {tuple(map(int, EXPECTED_CONTINUATION))}

    lefts = sorted(word[:cut] for word in survivors)
    assert len(lefts) == len(set(lefts)) == EXPECTED_SURVIVORS
    assert all(left[-1] == 2 for left in lefts)

    print(f"length={LENGTH} tail={TAIL}")
    print(f"survivors={len(survivors)} distinct-left-prefixes={len(lefts)}")
    print(f"fixed-right-half={EXPECTED_RIGHT}")
    print(f"fixed-forced-continuation={EXPECTED_CONTINUATION}")
    print("child survival distribution (left prefix):")
    for child_tail in (2, 3):
        histogram = Counter(survival(left, child_tail) for left in lefts)
        print(f"  tail={child_tail}: {dict(sorted(histogram.items()))}")

    print("left-prefix trie profile:")
    for position in range(cut):
        branches = Counter(left[position] for left in lefts)
        prefixes = len({left[: position + 1] for left in lefts})
        print(
            f"  position={position:2d} "
            f"ones={branches[1]:2d} twos={branches[2]:2d} "
            f"distinct-prefixes={prefixes:2d}"
        )

    print("surviving left prefixes:")
    for left in lefts:
        print(show(left))


if __name__ == "__main__":
    main()
