"""Exact local controls for finite-origin limiting-kernel rigidity."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def numbered_rule(rule: int, a: int, b: int, c: int) -> int:
    return (rule >> (4 * a + 2 * b + c)) & 1


def inverse_pair_tables(rule: int) -> list[list[int]]:
    """Recover the left input by exhaustive numbered-rule inversion."""
    tables = []
    for y in (0, 1):
        table = []
        for b, c in itertools.product((0, 1), repeat=2):
            candidates = [
                a for a in (0, 1) if numbered_rule(rule, a, b, c) == y
            ]
            assert len(candidates) == 1
            table.append(2 * candidates[0] + b)
        tables.append(table)
    return tables


def inverse_word(tables: list[list[int]], word: str) -> list[int]:
    images = []
    for state in range(4):
        for bit in reversed(word):
            state = tables[int(bit)][state]
        images.append(state)
    return images


def selected(probability: Fraction, observed_bit: int) -> Fraction:
    return probability if observed_bit else 1 - probability


def characteristic_ring(word: tuple[int, ...]) -> tuple[int, ...]:
    """Apply G using only the numbered Rule 30 truth table."""
    n = len(word)
    return tuple(
        numbered_rule(30, word[i], word[(i + 1) % n], word[(i + 2) % n])
        for i in range(n)
    )


def controls() -> dict:
    for a, b, c in itertools.product((0, 1), repeat=3):
        assert numbered_rule(30, a, b, c) == a ^ (b | c)
    assert numbered_rule(30, 0, 0, 0) == 0

    tables = inverse_pair_tables(30)
    assert tables == [[0, 2, 3, 3], [2, 0, 1, 1]]
    reset_images = {
        word: inverse_word(tables, word) for word in ("0010", "1010", "0100")
    }
    assert reset_images == {
        "0010": [3, 3, 3, 3],
        "1010": [1, 1, 1, 1],
        "0100": [3, 2, 2, 2],
    }
    assert (tables[0][0], tables[0][3]) == (0, 3)

    probabilities = [
        Fraction(0), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2),
        Fraction(2, 3), Fraction(3, 4), Fraction(1),
    ]
    transport_cases = 0
    for p, bit, gate in itertools.product(probabilities, (0, 1), (0, 1)):
        q = 1 - p if gate else p
        assert selected(q, bit ^ gate) == selected(p, bit)
        transport_cases += 1

    tail_a, tail_b = (0, 0, 1), (0, 1, 0)
    assert characteristic_ring(tail_a) == characteristic_ring(tail_b) == (1, 1, 1)
    gate_a, gate_b = tail_a[0] | tail_a[1], tail_b[0] | tail_b[1]
    assert (gate_a, gate_b) == (0, 1)
    signed_bias = 1 - 2 * Fraction(1, 3)
    assert (-1) ** gate_a * signed_bias != (-1) ** gate_b * signed_bias

    # For each fixed site and window, an exact threshold puts the initial
    # tail wholly to the left of its leftmost nonzero bit. Infinite right
    # halves are included as functions, rather than truncated to finite rows.
    rows = [
        (-2, lambda j: int(j in {-2, 0, 3})),
        (0, lambda j: int(j == 0)),
        (3, lambda j: int(j >= 3 and j % 2 == 1)),
    ]
    geometry_cases = 0
    for (left_edge, row), site, width in itertools.product(
        rows, (-3, 0, 4), range(1, 7)
    ):
        threshold = max(0, site, site + width - left_edge + 1)
        for time in (threshold, threshold + 7):
            j = site - time
            assert j <= 0 and j + width < left_edge
            assert row(j) == 0
            assert all(row(j + offset) == 0 for offset in range(1, width + 1))
            geometry_cases += 1

    epsilon = Fraction(1, 4)
    separate_continuity_cases = 0
    for time in range(1, 9):
        # Strict future viewed from site -time of the singleton.
        future = tuple(int(j == time - 1) for j in range(time))
        q_on_future = epsilon + (1 - 2 * epsilon) * future[time - 1]
        q_on_zero = epsilon
        assert q_on_future - q_on_zero == Fraction(1, 2)
        separate_continuity_cases += 1

    # Rule 90 is left permutive but its inverse-pair maps are permutations;
    # the Rule 30 reset proof cannot be transferred to it.
    rule90_tables = inverse_pair_tables(90)
    assert all(sorted(table) == list(range(4)) for table in rule90_tables)
    assert len(set(inverse_word(rule90_tables, "0010"))) == 4
    # Symmetry forces its center to zero after every update.
    assert all(numbered_rule(90, bit, center, bit) == 0
               for bit, center in itertools.product((0, 1), repeat=2))

    return {
        "numbered_rule30_gates": 8,
        "rule30_inverse_tables": tables,
        "reset_and_nonreset_images": reset_images,
        "zero_output_distinct_fixed_inverse_states": [0, 3],
        "rational_selected_probability_transport_cases": transport_cases,
        "periodic_tail_collision": {
            "tails": [list(tail_a), list(tail_b)],
            "common_image": [1, 1, 1],
            "opposite_gate_bits": [gate_a, gate_b],
        },
        "finite_left_initial_tail_geometry_cases": geometry_cases,
        "separate_continuity_countercontrol_cases": separate_continuity_cases,
        "rule90_inverse_tables": rule90_tables,
        "rule90_symmetric_center_gates": 4,
    }


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    report = HERE / "RESULTS.md"
    if args.report_sha is not None:
        assert digest(report) == args.report_sha, "Report differs from approved hash"
    if args.write_receipt and args.report_sha is None:
        parser.error("--write-receipt requires --report-sha")

    paths = [
        report,
        Path(__file__).resolve(),
        ROOT / "experiments/rule30/conditional-entropy-rigidity/RESULTS.md",
        ROOT / "experiments/rule30/conditional-entropy-rigidity/RESULTS-BOUNDARY-COUPLING.md",
        ROOT / "experiments/rule30/nonstationary-entropy-rigidity/RESULTS.md",
    ]
    receipt = {
        "status": "PASS",
        "scope": (
            "Exact finite controls only. The all-site, all-time and weak-limit "
            "statements have written proofs; no singleton limiting kernel is certified."
        ),
        "controls": controls(),
        "sha256": {str(path.relative_to(ROOT)): digest(path) for path in paths},
    }
    destination = (
        HERE / "verification.json"
        if args.write_receipt
        else Path("/tmp/rule30-finite-origin-kernel-rigidity-verification.json")
    )
    destination.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print(json.dumps({
        "status": "PASS", "receipt": str(destination), "controls": receipt["controls"],
    }))


if __name__ == "__main__":
    main()
