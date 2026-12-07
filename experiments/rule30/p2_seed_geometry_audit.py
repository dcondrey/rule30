"""Late-cut boundary/history obstruction, with independently replayed witnesses.

The all-length proof is in RESULTS-p2-seed-geometry-audit.md. These finite
checks concern alternative finite rows, not the singleton's future trace.
No third-party dependencies are required.
"""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


def packed_step(row: int) -> int:
    # If the current origin is -a-r, the next is -a-r-1.
    return (row << 2) ^ ((row << 1) | row)


def seed_row(age: int) -> int:
    row = 1
    for _ in range(age):
        row = packed_step(row)
    return row


def center_after(row: int, age: int, steps: int) -> int:
    for _ in range(steps):
        row = packed_step(row)
    return (row >> (age + steps)) & 1


def scalar_step(cells: set[int]) -> set[int]:
    # Independently evaluate the numbered rule's truth table.
    return {
        i for i in range(min(cells) - 1, max(cells) + 2)
        if (30 >> (4 * int(i - 1 in cells) + 2 * int(i in cells)
                   + int(i + 1 in cells))) & 1
    }


def finite_predecessor(row: int) -> int | None:
    """Unique finite predecessor, normalized to its leftmost occupied bit.

    Both extreme occupied positions expand by one under Rule 30. Solve
    from the right using left permutivity, then check the complete output.
    """
    assert row > 0 and row & 1
    width = row.bit_length()
    if width < 3:
        return None
    candidate = 0
    for j in range(width - 1, 1, -1):
        bit = ((row >> j) & 1) ^ (((candidate >> (j - 1)) & 1)
                                 | ((candidate >> j) & 1))
        candidate |= bit << (j - 2)
    if not candidate or not candidate & 1 or candidate.bit_length() != width - 2:
        return None
    return candidate if packed_step(candidate) == row else None


def ancestry(row: int) -> tuple[int, int]:
    depth = 0
    while (previous := finite_predecessor(row)) is not None:
        row = previous
        depth += 1
    return depth, row


def ancestry_checks() -> dict:
    checked = 0
    for width in range(1, 12):
        expected = {}
        if width >= 3:
            parent_width = width - 2
            for bits in range(1 << max(parent_width - 2, 0)):
                parent = (bits << 1) | 1 | (1 << (parent_width - 1))
                cells = {j for j in range(parent_width) if (parent >> j) & 1}
                output = sum(1 << (j + 1) for j in scalar_step(cells))
                assert output not in expected
                expected[output] = parent
        for bits in range(1 << max(width - 2, 0)):
            row = (bits << 1) | 1 | (1 << (width - 1))
            assert finite_predecessor(row) == expected.get(row)
            checked += 1
    for age in range(129):
        assert ancestry(seed_row(age)) == (age, 1)
    return {"exhaustive_finite_inverse_rows": checked,
            "exact_singleton_ancestry_ages_checked": 129}


def synthesize(age: int, history: int, depth: int, tail: tuple[int, ...]) -> dict:
    assert depth >= 2 and age >= history + len(tail) + depth
    actual = seed_row(age)
    candidate = actual
    flips = []
    for relative_time, desired in enumerate(tail, history + 1):
        if center_after(candidate, age, relative_time) != desired:
            candidate ^= 1 << (age - relative_time)
            flips.append(-relative_time)
    assert candidate & 1 and candidate >> (2 * age) == 1
    assert candidate >> (age - history) == actual >> (age - history)
    edge_mask = (1 << depth) - 1
    assert (candidate & edge_mask) == (actual & edge_mask)
    cells = {i - age for i in range(2 * age + 1) if (candidate >> i) & 1}
    reference = {0}
    for _ in range(age):
        reference = scalar_step(reference)
    assert reference == {i - age for i in range(2 * age + 1)
                         if (actual >> i) & 1}
    row, seed = candidate, actual
    traces, seed_traces = [], []
    # Replay well beyond the prescribed center tail, including every edge.
    horizon = history + len(tail) + 2 * depth + 7
    checks = 0
    for r in range(horizon + 1):
        nominal_age = age + r
        assert cells == {i - nominal_age for i in range(2 * nominal_age + 1)
                         if (row >> i) & 1}
        assert reference == {i - nominal_age for i in range(2 * nominal_age + 1)
                             if (seed >> i) & 1}
        common_half_threshold = nominal_age + r - history
        assert row >> common_half_threshold == seed >> common_half_threshold
        assert min(cells) == -nominal_age and max(cells) == nominal_age
        assert -nominal_age + 1 in cells  # Mandatory left-edge 11 defect.
        for j in range(depth):
            assert int(-nominal_age + j in cells) == int(-nominal_age + j in reference)
            assert int(nominal_age - j in cells) == int(nominal_age - j in reference)
            checks += 2
        traces.append(int(0 in cells))
        seed_traces.append(int(0 in reference))
        if r < horizon:
            row, seed = packed_step(row), packed_step(seed)
            cells, reference = scalar_step(cells), scalar_step(reference)
    assert traces[:history + 1] == seed_traces[:history + 1]
    assert traces[history + 1:history + len(tail) + 1] == list(tail)
    changed = candidate ^ actual
    assert all(history + 1 <= -i <= history + len(tail) for i in flips)
    assert changed.bit_count() == len(flips)
    ancestor_depth, ancestral_core = ancestry(candidate)
    cut_row = candidate
    for _ in range(history):
        cut_row = packed_step(cut_row)
    cut_ancestor_depth, cut_core = ancestry(cut_row)
    assert cut_ancestor_depth == ancestor_depth + history
    assert cut_core == ancestral_core
    assert age - ancestor_depth == (ancestral_core.bit_length() - 1) // 2
    assert (candidate == actual) == (ancestor_depth == age)
    return {
        "seed_age_at_cut_start": age,
        "exact_seed_center_history_steps": history,
        "moving_edge_depth": depth,
        "prescribed_tail": list(tail),
        "prescribed_signed_sum": sum(1 - 2 * value for value in tail),
        "changed_initial_positions": flips,
        "actual_seed_row_hex": hex(actual),
        "alternative_row_hex": hex(candidate),
        "seed_center_trace": seed_traces,
        "alternative_center_trace": traces,
        "replay_steps": horizon,
        "independent_edge_comparisons": checks,
        "alternative_initial_one_count": candidate.bit_count(),
        "finite_ancestry_depth_at_start": ancestor_depth,
        "finite_ancestry_depth_at_observation_cut": cut_ancestor_depth,
        "seed_age_at_observation_cut": age + history,
        "origin_deficit": age - ancestor_depth,
        "ancestral_core_hex": hex(ancestral_core),
    }


def local_edge_checks() -> dict:
    checked = 0
    for width in range(1, 9):
        mask = (1 << width) - 1
        for word in range(1 << width):
            # Closed left-front and right-front transitions, all words.
            left = ((word << 2) ^ ((word << 1) | word)) & mask
            right = (word ^ ((word << 1) | (word << 2))) & mask
            for j in range(width):
                bit = lambda k: (word >> k) & 1 if k >= 0 else 0
                assert (left >> j) & 1 == bit(j - 2) ^ (bit(j - 1) | bit(j))
                assert (right >> j) & 1 == bit(j) ^ (bit(j - 1) | bit(j - 2))
                checked += 2
    return {"closed_edge_bit_checks": checked}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path("experiments/rule30/p2_seed_geometry_audit.json"))
    args = parser.parse_args()
    exhaustive_cases = 0
    exhaustive_edge_checks = 0
    for history, depth, length in itertools.product(range(3), range(2, 5), range(1, 7)):
        for tail in itertools.product((0, 1), repeat=length):
            record = synthesize(history + depth + length, history, depth, tail)
            exhaustive_cases += 1
            exhaustive_edge_checks += record["independent_edge_comparisons"]
    witnesses = []
    for age, history, depth, length in ((64, 8, 8, 32), (128, 16, 16, 64)):
        for sign in (0, 1):
            witnesses.append(synthesize(age, history, depth, (sign,) * length))
    artifact = {
        "status": "Exact alternative-row obstruction; no singleton P2 estimate",
        "local_checks": local_edge_checks(),
        "ancestry_checks": ancestry_checks(),
        "exhaustive_prescribed_tail_cases": exhaustive_cases,
        "exhaustive_independent_edge_comparisons": exhaustive_edge_checks,
        "witnesses": witnesses,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    args.output.write_text(json.dumps(artifact, indent=2) + "\n")
    print(json.dumps({"output": str(args.output),
                      "exhaustive_tail_cases": exhaustive_cases,
                      "independent_edge_comparisons": exhaustive_edge_checks,
                      "witnesses": len(witnesses)}, indent=2))


if __name__ == "__main__":
    main()
