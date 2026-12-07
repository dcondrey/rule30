from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


WORD = tuple(map(int, "100010110100111"))


def numbered(left: int, center: int, right: int) -> int:
    return (30 >> (4 * left + 2 * center + right)) & 1


def shift(row: tuple[int, ...], distance: int) -> tuple[int, ...]:
    return tuple(row[(i + distance) % len(row)] for i in range(len(row)))


def ordinary_step(row: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(
        numbered(row[(i - 1) % len(row)], row[i], row[(i + 1) % len(row)])
        for i in range(len(row))
    )


def mixed_parity_control() -> dict:
    word = tuple(map(int, "110001100"))
    size = len(word)
    rows = []
    row = word
    for _ in range(57):
        rows.append(row)
        row = shift(ordinary_step(row), 1)
    assert row == word
    assert len(set(rows)) == 57
    assert rows[19] == shift(word, 6)
    assert rows[38] == shift(word, 12)
    assert all(rows[19 + t] == shift(rows[t], 6) for t in range(38))
    assert all(shift(word, distance) != word for distance in range(1, size))
    assert all(rows[t] != word for t in (1, 3, 19))
    first_sums = [sum(row[i] for row in rows[:19]) for i in range(size)]
    assert first_sums == [10, 9, 9, 10, 8, 11, 11, 9, 10]
    columns = [tuple(row[i] for row in rows) for i in range(size)]
    weights = [sum(column) for column in columns]
    assert weights == [31, 26, 30] * 3
    assert {weight % 2 for weight in weights} == {0, 1}
    for i in range(size):
        assert weights[i] == sum(first_sums[(i + 6 * j) % size] for j in range(3))
        for t in range(57):
            assert columns[i][(t + 1) % 57] ^ columns[i][t] == (
                columns[(i + 1) % size][t] | columns[(i + 2) % size][t]
            )
    pairs = [(columns[i], columns[(i + 1) % size]) for i in range(size)]
    assert len(set(pairs)) == size
    return {
        "word_low_coordinate_first": "".join(map(str, word)),
        "first_twenty_rows": ["".join(map(str, row)) for row in rows[:20]],
        "nineteen_step_action": "sigma^6",
        "least_spatial_period": size,
        "least_characteristic_period": 57,
        "proper_temporal_divisor_rows": {
            str(t): "".join(map(str, rows[t])) for t in (1, 3, 19)
        },
        "distinct_characteristic_rows": len(set(rows)),
        "characteristic_spacetime_bits_checked": 57 * size,
        "cyclic_column_equations_checked": 57 * size,
        "first_nineteen_column_sums": first_sums,
        "temporal_column_weights": weights,
        "column_weight_parities": [weight % 2 for weight in weights],
        "distinct_cycle_column_pairs": len(set(pairs)),
        "scope": "One recurrent spatial cycle has mixed temporal-weight parity; no ambient-component branching or singleton conclusion.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    size = len(WORD)
    local_cases = []
    for i in range(size):
        triple = (WORD[(i - 1) % size], WORD[i], WORD[(i + 1) % size])
        output = numbered(*triple)
        target = WORD[(i + 3) % size]
        assert output == target
        local_cases.append({
            "residue": i,
            "neighborhood": "".join(map(str, triple)),
            "output": output,
            "shift_three_target": target,
        })
    assert ordinary_step(WORD) == shift(WORD, 3)
    assert ordinary_step(WORD) != shift(WORD, -3)
    assert sum(WORD) == 8
    smaller_spatial_periods = []
    for distance in range(1, size):
        witness = next(i for i in range(size) if WORD[i] != WORD[(i + distance) % size])
        smaller_spatial_periods.append({"distance": distance, "mismatch_residue": witness})

    rows = []
    row = WORD
    for t in range(size):
        assert row == shift(WORD, 4 * t)
        rows.append(row)
        row = shift(ordinary_step(row), 1)
        assert row == shift(WORD, 4 * (t + 1))
    assert row == WORD
    assert len(set(rows)) == size
    columns = [tuple(row[i] for row in rows) for i in range(size)]
    assert [sum(column) for column in columns] == [8] * size
    assert len(set(columns)) == size
    for i in range(size):
        for t in range(size):
            assert columns[i][(t + 1) % size] ^ columns[i][t] == (
                columns[(i + 1) % size][t] | columns[(i + 2) % size][t]
            )
    column_pairs = [(columns[i], columns[(i + 1) % size]) for i in range(size)]
    assert len(set(column_pairs)) == size

    here = Path(__file__).resolve().parent
    receipt = {
        "status": "passed",
        "artifacts": {
            "RESULTS.md": hashlib.sha256((here / "RESULTS.md").read_bytes()).hexdigest(),
            "verify_parity_selector.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        "word_low_coordinate_first": "".join(map(str, WORD)),
        "shift_convention": "(sigma x)_i=x_(i+1)",
        "numbered_rule": 30,
        "all_coordinate_reduction": "the fifteen residues of the spatially periodic row",
        "local_neighborhood_checks": local_cases,
        "ordinary_rule_action": "sigma^3",
        "characteristic_action": "sigma^4",
        "wrong_shift_sign_control_rejected": True,
        "least_spatial_period": size,
        "smaller_spatial_period_mismatches": smaller_spatial_periods,
        "least_characteristic_period": size,
        "distinct_characteristic_rows": len(set(rows)),
        "characteristic_spacetime_bits_checked": size * size,
        "cyclic_column_equations_checked": size * size,
        "temporal_column_weights": [sum(column) for column in columns],
        "distinct_cycle_column_pairs": len(set(column_pairs)),
        "mixed_parity_control": mixed_parity_control(),
        "scope": "Exact period-fifteen and period-fifty-seven counterexamples to odd temporal-column weight and spatial parity constancy on recurrent cycles; no ambient-component classification, entropy branching, or singleton claim.",
    }
    rendered = json.dumps(receipt, indent=2) + "\n"
    if args.write:
        (here / "parity_selector_verification.json").write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
