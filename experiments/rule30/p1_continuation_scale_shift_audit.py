#!/usr/bin/env python3
"""Bounded independent controls for the all-length continuation scale shift.

The proof is in docs/rule30/RESULTS-p1-continuation-scale-shift.md.
These controls do not establish mortality or a uniform survival bound.
Uses only the Python standard library and maintained solver-free modules.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from functools import lru_cache
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P1 = HERE / "p1-period2-invariant"
sys.path.insert(0, str(P1))

from constant_tail_scale import append_dependency_edge  # noqa: E402
from dyadic_periodicity_analyzer import BOUNDARY, cone_local  # noqa: E402

Word = tuple[int, ...]


def scalar_phi(left: int, right: int) -> int:
    """Independent Boolean reconstruction; no maintained transition table."""
    high, low = right >> 1, right & 1
    activity = int(left != 0)
    return 2 * (high ^ activity) + (
        low ^ ((1 ^ (left & 1)) & high) ^ activity
    )


def scalar_edge(word: Word) -> Word:
    """Reconstruct each cell by recursive coordinates, not edge appends."""
    @lru_cache(maxsize=None)
    def cell(end: int, order: int) -> int:
        if order == 0:
            return word[end] ^ 3
        if order == 1:
            return scalar_phi(word[end - 1], word[end] ^ 3)
        return scalar_phi(cell(end - 1, order - 2), cell(end, order - 1))

    return tuple(cell(len(word) - 1, d) for d in range(len(word)))


def scalar_inverse(word: Word) -> Word:
    """Build the complete inverse cut from independent scalar edges."""
    return tuple(scalar_edge(word[:k])[-1] for k in range(1, len(word) + 1))


def scalar_wedge(word: Word, depth: int) -> Word:
    cut = scalar_inverse(word)
    for _ in range(depth):
        cut = tuple(scalar_phi(a, b) for a, b in zip(cut, cut[1:]))
    return cut


def maintained_edge(word: Word) -> Word:
    edge: Word = ()
    previous = None
    for symbol in word:
        edge = append_dependency_edge(edge, previous, symbol)
        previous = symbol
    return edge


def continuation(source: Word, tail: int, length: int) -> Word:
    """Force both output bits, allowing all four appended endpoint symbols."""
    edge = maintained_edge((0,) * len(source) + source)
    previous = source[-1]
    result = []
    for _ in range(length):
        candidates = [
            (symbol, append_dependency_edge(edge, previous, symbol))
            for symbol in range(4)
        ]
        candidates = [(q, e) for q, e in candidates if e[-1] == tail]
        assert len(candidates) == 1
        previous, edge = candidates[0]
        result.append(previous)
    return tuple(result)


def first_failure(source: Word, suffix: Word, hard_core: bool) -> int | None:
    previous = source[-1]
    for index, symbol in enumerate(suffix):
        if symbol not in (1, 2) or (hard_core and previous == symbol == 1):
            return index
        previous = symbol
    return None  # No inference about infinite survival from a bounded prefix.


def audit() -> dict:
    for left, right in product(range(4), repeat=2):
        assert scalar_phi(left, right) == cone_local(left, right)
    assert tuple(q ^ 3 for q in range(4)) == tuple(BOUNDARY)

    # The omitted cut cell really is necessary: full edges need not agree.
    full_left = maintained_edge((0, 1, 0, 0))
    full_right = maintained_edge((0, 0, 0, 0))
    assert full_left == (3, 2, 1, 1)
    assert full_right == (3, 2, 1, 2)
    assert full_left[:-1] == full_right[:-1] and full_left != full_right

    scalar_cases = 0
    for length in range(1, 7):
        for word in product(range(4), repeat=length):
            assert scalar_edge(word) == maintained_edge(word)
            scalar_cases += 1

    live_cases = 0
    for n in range(1, 6):
        for source in product(range(4), repeat=n):
            for pair in product(range(4), repeat=2):
                left = maintained_edge((0,) * n + source + pair)[:-1]
                right = maintained_edge((0,) * (n + 1) + source[1:] + pair)[:-1]
                assert left == right
                live_cases += 1

    continuation_cases = 0
    horizon_cases = {"binary": 0, "hard_core_with_junction": 0}
    for n in range(1, 9):
        for source in product((1, 2), repeat=n):
            for tail in (2, 3):
                suffix = continuation(source, tail, 12)
                shifted = source[1:] + suffix[:2]
                following = continuation(shifted, tail, 10)
                assert following == suffix[2:]
                assert scalar_wedge(source + suffix, n) == (tail,) * 12
                assert scalar_wedge(shifted + following, n + 1) == (tail,) * 10
                for hard_core, name in (
                    (False, "binary"), (True, "hard_core_with_junction")
                ):
                    horizon = first_failure(source, suffix, hard_core)
                    if horizon is not None and horizon >= 2:
                        assert first_failure(shifted, following, hard_core) == horizon - 2
                        assert (horizon - 2) + 2 * len(shifted) == horizon + 2 * n
                        horizon_cases[name] += 1
                continuation_cases += 1

    arbitrary_source_cases = 0
    for n in range(1, 4):
        for source in product(range(4), repeat=n):
            for tail in (2, 3):
                suffix = continuation(source, tail, 7)
                shifted = source[1:] + suffix[:2]
                assert continuation(shifted, tail, 5) == suffix[2:]
                assert scalar_wedge(source + suffix, n) == (tail,) * 7
                arbitrary_source_cases += 1

    source_paths = (
        Path(__file__), P1 / "constant_tail_scale.py",
        P1 / "dyadic_periodicity_analyzer.py",
    )
    return {
        "status": "PASS",
        "scope": "Bounded implementation controls for symbolic all-length identities; no mortality claim.",
        "counts": {
            "local_phi_pairs": 16,
            "boundary_symbols": 4,
            "independent_four_state_edges_lengths_1_to_6": scalar_cases,
            "live_shift_all_sources_lengths_1_to_5_all_appended_pairs": live_cases,
            "binary_continuation_source_tail_cases_lengths_1_to_8": continuation_cases,
            "arbitrary_continuation_source_tail_cases_lengths_1_to_3": arbitrary_source_cases,
            "finite_horizon_recurrence": horizon_cases,
        },
        "continuation_windows": {"binary_before_shift": 12, "binary_after_shift": 10,
                                 "arbitrary_before_shift": 7, "arbitrary_after_shift": 5},
        "full_edge_negative_control": {
            "left_input": [0, 1, 0, 0], "right_input": [0, 0, 0, 0],
            "left_edge": full_left, "right_edge": full_right,
        },
        "source_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in source_paths
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=HERE / "p1-continuation-scale-shift-audit.json")
    args = parser.parse_args()
    result = audit()
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "counts": result["counts"]}))


if __name__ == "__main__":
    main()
