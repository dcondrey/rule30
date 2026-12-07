"""Actual-source certificates for the finite-window linear-factor obstruction.

Searches scalar local factors into Rules 90/150, including clock parity.
The all-width obstruction has a separate derivative proof in canonical D1.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from check_defect_consumer import physical_rows, step


def output_word(word: int, width: int) -> int:
    return sum(((30 >> (4 * ((word >> site) & 1) +
                         2 * ((word >> (site + 1)) & 1) +
                         ((word >> (site + 2)) & 1))) & 1) << site
               for site in range(width))


def factor_equation(word: int, width: int, phase: int, middle: int) -> int:
    size, mask = 1 << width, (1 << width) - 1
    result = 1 << ((1 - phase) * size + output_word(word, width))
    for shift, coefficient in ((0, 1), (1, middle), (2, 1)):
        if coefficient:
            result ^= 1 << (phase * size + ((word >> shift) & mask))
    return result


def eliminate(equations: list[int], low_first: bool = False) -> dict[int, int]:
    basis = {}
    for equation in equations:
        while equation:
            pivot = ((equation & -equation).bit_length() - 1 if low_first else
                     equation.bit_length() - 1)
            if pivot in basis:
                equation ^= basis[pivot]
            else:
                basis[pivot] = equation
                break
    return basis


def matrix_apply(matrix: tuple[int, int], vector: int) -> int:
    return sum(((row & vector).bit_count() % 2) << channel for channel, row in enumerate(matrix))


def vector_controls(contexts: list[tuple[int, int]], width: int) -> list[dict]:
    size, mask = 1 << width, (1 << width) - 1
    dimension = 4 * size
    controls = []
    for first in range(4):
        for second in range(4):
            matrix = first, second
            equations = []
            for phase, word in contexts:
                for channel in range(2):
                    equation = 1 << (2 * ((1 - phase) * size + output_word(word, width)) + channel)
                    for shift in (0, 1):
                        equation ^= 1 << (2 * (phase * size + ((word >> shift) & mask)) + channel)
                    for input_channel in range(2):
                        if matrix[channel] & (1 << input_channel):
                            equation ^= 1 << (2 * (phase * size + ((word >> 2) & mask)) + input_channel)
                    equations.append(equation)
            constants = []
            for vector in range(4):
                next_vector = matrix_apply(matrix, vector)
                if matrix_apply(matrix, next_vector) != vector:
                    continue
                assignment = sum(((value >> channel) & 1) << (2 * (phase * size + word) + channel)
                                 for phase, value in enumerate((vector, next_vector))
                                 for word in range(size) for channel in range(2))
                assert all((equation & assignment).bit_count() % 2 == 0 for equation in equations)
                constants.append(assignment)
            constant_dimension = (len(constants)).bit_length() - 1
            basis = eliminate(equations)
            assert len(basis) == len(eliminate(equations, low_first=True)) == dimension - constant_dimension
            quiescent = equations + [1 << (2 * phase * size + channel)
                                     for phase in range(2) for channel in range(2)]
            assert len(eliminate(quiescent)) == dimension
            controls.append({"width": width, "right_transport_matrix_rows": matrix,
                             "right_transport_invertible": len({matrix_apply(matrix, vector)
                                                                 for vector in range(4)}) == 4,
                             "left_and_center_matrices": "identity", "clock_phases": 2,
                             "unknown_entries": dimension, "equation_rank": len(basis),
                             "constant_kernel_dimension": constant_dimension,
                             "quiescent_rank": dimension, "nonconstant_factors": 0})
    assert len(controls) == 16
    return controls


def main() -> None:
    here = Path(__file__).resolve()
    root = here.parents[4]
    rows = physical_rows(93)
    controls, certificates, vectors = [], [], []
    for width in range(1, 7):
        witnessed = {}
        for time in range(93):
            for left in range(-time - width - 1, time + 2):
                word = sum(int(left + site in rows[time]) << site for site in range(width + 2))
                witnessed.setdefault((time % 2, word), (time, left))
        assert len(witnessed) == 2 * (1 << (width + 2))
        contexts = []
        for (phase, word), (time, left) in sorted(witnessed.items()):
            actual_output = sum(int(left + 1 + site in rows[time + 1]) << site for site in range(width))
            assert actual_output == output_word(word, width)
            contexts.append({"phase": phase, "input_word": word, "time": time,
                             "left_site": left, "actual_next_word": actual_output})
        dimension = 2 * (1 << width)
        all_one = (1 << dimension) - 1
        for middle, rule in ((0, 90), (1, 150)):
            equations = [factor_equation(word, width, phase, middle) for phase, word in sorted(witnessed)]
            basis = eliminate(equations)
            assert len(basis) == len(eliminate(equations, low_first=True))
            expected_rank = dimension - middle
            assert len(basis) == expected_rank
            if middle:
                assert all((equation & all_one).bit_count() % 2 == 0 for equation in equations)
            quiescent = equations + [1, 1 << (1 << width)]
            assert len(eliminate(quiescent)) == dimension
            controls.append({"width": width, "target_rule": rule, "clock_phases": 2,
                             "unknown_boolean_table_entries": dimension,
                             "actual_source_contexts": len(contexts), "equation_rank": len(basis),
                             "quiescent_rank": dimension,
                             "nonconstant_factors": 0,
                             "echelon_pivots_hex": {str(pivot): hex(value) for pivot, value in sorted(basis.items())}})
        certificates.append({"width": width, "last_required_clock": max(t for t, _ in witnessed.values()),
                             "contexts": contexts})
        if width <= 4:
            vectors.extend(vector_controls(sorted(witnessed), width))
    pair_failure = {"actual_source_clock": 1, "input_word": [1, 1, 1],
                    "rule30_center_at_clock_two": 0, "rule150_prediction": 1}
    assert rows[1] == {-1, 0, 1}
    assert 0 not in rows[2] and 0 in step(rows[1], 150)
    paths = [here, here.with_name("check_defect_consumer.py"), here.with_name("defect_consumer.py"),
             here.with_name("check_restricted_rectangle.py"),
             root / "docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md"]
    report = {"status": "PASS", "schema": "rule30.local-linear-factor.v1",
              "bound_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in paths},
              "complete_original_rule_rows": [sorted(row) for row in rows],
              "actual_source_context_certificates": certificates, "linear_systems": controls,
              "coupled_linear_field_systems": vectors,
              "identity_factor_failure": pair_failure,
              "all_width_claim": "Every finite-window, finite-clock-period factor from Rule 30 into a vector linear nearest-neighbor rule is spatially constant on arbitrary rows",
              "actual_source_scope": "Widths 1..6 and clock parity only; no all-width source language theorem",
              "prize_status": "No gate, universality, cancellation or sublinear center theorem proved"}
    here.with_name("local_linear_factor_verification.json").write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({"status": "PASS", "actual_source_contexts": sum(len(c["contexts"]) for c in certificates),
                      "complete_source_rows": len(rows), "maximum_width": 6,
                      "maximum_required_clock": max(c["last_required_clock"] for c in certificates),
                      "full_rank_quiescent_scalar_systems": len(controls),
                      "full_rank_quiescent_coupled_systems": len(vectors)}, indent=2))


if __name__ == "__main__":
    main()
