"""Observation 4.3's untried comparison: are the extremal sources a bounded-period family?

For each n and tail c, enumerate every hard-core W attaining max-surv(n, c) and
record what the paper's hypothesis needs:

  1. smallest period of W, or "aperiodic" (no period < |W|);
  2. whether W has the single-defect shape 2^a 1 2^b;
  3. the forced continuation C up to the failure symbol, and its smallest period;
  4. the failure symbol and its offset from the end of the survival window.

Hypothesis under test (read off Observation 4.3, not invented here): extremal
sources are prefixes of purely periodic hard-core sequences of bounded period,
or single-defect words 2^a 1 2^b; extremal continuations sit in a periodic orbit
until one phase slip.

KILL CONDITION: the smallest periods of the extremal sources grow with n.  Then
the family is not finite and the finite-list-of-rays shape dies.  PROMOTE: the
periods are bounded uniformly over the tested n.

This only reports.  It does not decide bounded-vs-growing on the operator's
behalf; the table is printed so the trend is visible, including the ambiguous
case where periods grow slowly.
"""

from __future__ import annotations

import argparse

from constant_tail_ordered_matching import forced_trace
from constant_tail_scale import hard_core_extension_length
from rank_zero_separator import hard_core_prefixes

Vector = tuple[int, ...]


def smallest_period(word: Vector) -> int | None:
    """Smallest p < len(word) with word[i] == word[i-p]; None if aperiodic."""

    for period in range(1, len(word)):
        if all(word[index] == word[index - period] for index in range(period, len(word))):
            return period
    return None


def single_defect(word: Vector) -> bool:
    """Is the word of the shape 2^a 1 2^b (exactly one 1)?"""

    return word.count(1) == 1 and set(word) <= {1, 2}


def survival(word: Vector, tail: int) -> tuple[int, Vector]:
    extension, _ = forced_trace(word, tail)
    return hard_core_extension_length(word, tuple(extension)), tuple(extension)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--first", type=int, default=8)
    parser.add_argument("--last", type=int, default=18)
    options = parser.parse_args()

    print(
        f"{'n':>3} {'c':>2} {'surv':>5} {'#extremal':>9} "
        f"{'source periods':>22} {'#1-defect':>9} {'cont periods':>16}"
    )
    for length in range(options.first, options.last + 1):
        words = list(hard_core_prefixes(length))
        for tail in (2, 3):
            scored = [(survival(word, tail), word) for word in words]
            best = max(count for (count, _), _ in scored)
            extremal = [
                (word, extension, count)
                for (count, extension), word in scored
                if count == best
            ]
            periods = sorted(
                {smallest_period(word) or 0 for word, _, _ in extremal}
            )
            defects = sum(1 for word, _, _ in extremal if single_defect(word))
            continuations = sorted(
                {
                    smallest_period(extension[:count]) or 0
                    for _, extension, count in extremal
                    if count
                }
            )
            shown = ",".join("ap" if p == 0 else str(p) for p in periods)
            shown_c = ",".join("ap" if p == 0 else str(p) for p in continuations)
            print(
                f"{length:3d} {tail:2d} {best:5d} {len(extremal):9d} "
                f"{shown:>22} {defects:9d} {shown_c:>16}"
            )
            for word, extension, count in extremal[:3]:
                failure = extension[count] if count < len(extension) else None
                print(
                    f"        W={''.join(map(str, word))} "
                    f"C={''.join(map(str, extension[:count]))} "
                    f"fail={failure}"
                )


if __name__ == "__main__":
    main()
