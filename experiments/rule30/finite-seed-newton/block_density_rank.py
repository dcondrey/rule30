"""Check leading Fourier interactions and finite captured bulk-refill witnesses."""

from __future__ import annotations

from fractions import Fraction
import json
from pathlib import Path

from defect_rank import core_step, normalize
from highest_bit_capacity import history
from support_core_cylinders import core_history
from support_stop_cylinders import physical_history
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
PREFIX_WIDTH = 109


def walsh(values: list[int]) -> list[int]:
    result = list(values)
    stride = 1
    while stride < len(result):
        for base in range(0, len(result), 2 * stride):
            for j in range(stride):
                a, b = result[base + j], result[base + stride + j]
                result[base + j], result[base + stride + j] = a + b, a - b
        stride *= 2
    return result


def rational_rank(matrix: list[list[int]]) -> int:
    rows = [[Fraction(value) for value in row] for row in matrix]
    rank = 0
    for column in range(len(rows[0])):
        pivot = next((j for j in range(rank, len(rows)) if rows[j][column]), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        scale = rows[rank][column]
        rows[rank] = [value / scale for value in rows[rank]]
        for j in range(rank + 1, len(rows)):
            scale = rows[j][column]
            if scale:
                rows[j] = [a - scale * b for a, b in zip(rows[j], rows[rank])]
        rank += 1
    return rank


def leading_matrix(span: int) -> dict:
    masks = [1] if span == 0 else [1 | (1 << span) | (inside << 1)
                                 for inside in range(1 << (span - 1))]
    input_width = span + 3
    output_masks = [mask for mask in range(1 << input_width)
                    if mask & 1 and mask >> (input_width - 1) & 1]
    columns = []
    for selected in masks:
        values = []
        for source in range(1 << input_width):
            parity = 0
            for j in range(span + 1):
                if selected >> j & 1:
                    left, center, right = ((source >> j) & 1,
                                           (source >> (j + 1)) & 1,
                                           (source >> (j + 2)) & 1)
                    assignment = 4 * left + 2 * center + right
                    bit = (30 >> assignment) & 1
                    assert bit == left ^ (center | right)
                    parity ^= bit
            values.append(1 if parity == 0 else -1)
        coefficients = walsh(values)
        columns.append([coefficients[mask] for mask in output_masks])
    matrix = [list(row) for row in zip(*columns)]
    rank = rational_rank(matrix)
    assert rank == len(masks)
    return {"input_span": span, "output_span": span + 2, "columns": len(masks),
            "rows": len(matrix), "rank_over_Q": rank, "integer_matrix": matrix}


def periodic_step(word: tuple[int, ...]) -> tuple[int, ...]:
    return tuple((30 >> (4 * word[(j - 1) % len(word)] + 2 * word[j]
                         + word[(j + 1) % len(word)])) & 1 for j in range(len(word)))


def periodic_energy(word: tuple[int, ...], ell: int, table: tuple[int, ...]) -> int:
    return sum(table[sum(word[(j + k) % len(word)] << k for k in range(ell))]
               for j in range(len(word)))


def positive_period(ell: int, table: tuple[int, ...]) -> tuple[tuple[int, ...], int]:
    for period in range(1, 13):
        for packed in range(1 << period):
            word = tuple((packed >> j) & 1 for j in range(period))
            after = word
            for _ in range(4):
                after = periodic_step(after)
            increment = periodic_energy(after, ell, table) - periodic_energy(word, ell, table)
            if increment > 0:
                return word, increment
    raise AssertionError("the registered sample has no positive period through12")


def energy(row: int, ell: int, table: tuple[int, ...]) -> int:
    assert table[0] == 0
    mask = (1 << ell) - 1
    return sum(table[((row >> j) if j >= 0 else (row << -j)) & mask]
               for j in range(1 - ell, row.bit_length()))


def repeated_seed(word: tuple[int, ...], copies: int) -> int:
    packed = sum(bit << j for j, bit in enumerate(word))
    repeated = packed * ((1 << (len(word) * copies)) - 1) // ((1 << len(word)) - 1)
    return 4454 | (repeated << PREFIX_WIDTH)


def refill_witness(ell: int, table: tuple[int, ...]) -> dict:
    word, bulk_increment = positive_period(ell, table)
    first = 2 * ell + PREFIX_WIDTH + 32
    base = repeated_seed(word, first)
    change, after = core_step(base)
    assert change == 1
    boundary = energy(after, ell, table) - energy(base, ell, table) - first * bulk_increment
    A, C = 2, -1000
    copies = max(first, (3 * A - C - boundary) // bulk_increment + 1)
    laws = []
    for n in sorted({first, first + 1, first + 2, copies}):
        seed = repeated_seed(word, n)
        delta, successor = core_step(seed)
        assert delta == 1 and successor.bit_length() == seed.bit_length() - 3
        observed = energy(successor, ell, table) - energy(seed, ell, table)
        assert observed == n * bulk_increment + boundary
        laws.append({"copies": n, "density_increment": observed})
    seed = repeated_seed(word, copies)
    rows = physical_history(seed, 23)
    states = tuple(normalize(row) for row in rows)
    assert states[1] == (1, core_step(seed)[1])
    reference = history(4454)["states"]
    assert seed & ((1 << PREFIX_WIDTH) - 1) == 4454
    assert [(d, core & 16383) for d, core in states] == [(d, core & 16383) for d, core in reference]
    assert min(d for d, _ in states) == 0
    assert next(k for k, (_, core) in enumerate(states) if core & 16383 in cap_states()) == 23
    potential_increment = C - 3 * A + copies * bulk_increment + boundary
    assert potential_increment > 0
    return {"block_length": ell, "density_table": list(table), "periodic_word": list(word),
            "bulk_increment_per_copy": bulk_increment, "minimum_copies": first,
            "boundary_constant": boundary, "selected_copies": copies,
            "seed_hex": hex(seed), "initial_width": seed.bit_length(), "A": A, "C": C,
            "first_unit_potential_increment": potential_increment, "first_X": 23,
            "checked_copy_laws": laws, "complete_numbered_replay": True}


def positive_excursion_period(ell: int, table: tuple[int, ...]) -> tuple[tuple[int, ...], int]:
    for period in range(1, 13):
        for packed in range(1 << period):
            word = tuple((packed >> j) & 1 for j in range(period))
            after = word
            for step in range(24):
                after = periodic_step(after)
                if step == 3:
                    before = after
            increment = periodic_energy(after, ell, table) - periodic_energy(before, ell, table)
            if increment > 0:
                return word, increment
    raise AssertionError("the registered excursion sample has no positive period through12")


def excursion_witness(ell: int, table: tuple[int, ...]) -> dict:
    word, bulk_increment = positive_excursion_period(ell, table)
    first = 2 * ell + PREFIX_WIDTH + 128

    def density_change(copies: int) -> int:
        states = core_history(repeated_seed(word, copies), 6)
        assert [debt for debt, _ in states] == [0, 1, 0, 0, 0, 0, 1]
        assert states[6][1].bit_length() - states[1][1].bit_length() == 20
        return energy(states[6][1], ell, table) - energy(states[1][1], ell, table)

    boundary = density_change(first) - first * bulk_increment
    copies = max(first, (-boundary) // bulk_increment + 1)
    laws = []
    for n in sorted({first, first + 1, first + 2, copies}):
        observed = density_change(n)
        assert observed == n * bulk_increment + boundary
        laws.append({"copies": n, "density_increment": observed})
    seed = repeated_seed(word, copies)
    rows = physical_history(seed, 23)
    states = tuple(normalize(row) for row in rows)
    assert states[:7] == core_history(seed, 6)
    assert [(d, core & 16383) for d, core in states] == [
        (d, core & 16383) for d, core in history(4454)["states"]]
    A, C = 2, -1000
    observed_potentials = [A * core.bit_length() + C * debt + energy(core, ell, table)
                           for debt, core in states]
    assert min(observed_potentials) >= 0
    increment = observed_potentials[6] - observed_potentials[1]
    assert increment == 20 * A + copies * bulk_increment + boundary and increment > 0
    assert next(k for k, (_, core) in enumerate(states) if core & 16383 in cap_states()) == 23
    return {"block_length": ell, "density_table": list(table), "periodic_word": list(word),
            "bulk_increment_per_copy": bulk_increment, "minimum_copies": first,
            "boundary_constant": boundary, "selected_copies": copies,
            "seed_hex": hex(seed), "initial_width": seed.bit_length(), "A": A, "C": C,
            "excursion_endpoints": [1, 6], "endpoint_debts": [1, 1],
            "width_increment": 20, "potential_increment": increment,
            "minimum_observed_potential": min(observed_potentials), "first_X": 23,
            "checked_copy_laws": laws, "complete_numbered_replay": True}


def audit() -> dict:
    matrices = [leading_matrix(span) for span in range(6)]
    samples = [(1, (0, 1)), (2, (0, 0, 0, 1)), (3, (0, 0, 0, 0, 0, 1, 0, 0))]
    witnesses = [refill_witness(ell, table) for ell, table in samples]
    excursions = [excursion_witness(ell, table) for ell, table in samples]
    rows = physical_history(4454, 6)
    states = tuple(normalize(row) for row in rows)
    assert [d for d, _ in states] == [0, 1, 0, 0, 0, 0, 1]
    widths = [core.bit_length() for _, core in states]
    assert widths == [13, 10, 21, 25, 29, 33, 30]
    return {"substance": "certified finite algebra and refill witnesses; all-range theorem proved in RESULTS.md",
            "leading_matrices": matrices, "refill_witnesses": witnesses, "excursion_witnesses": excursions,
            "constant_density_fixture": {"seed": 4454, "debts": [debt for debt, _ in states], "widths": widths,
                                         "cores": [str(core) for _, core in states],
                                         "first_two_changes": [1, -1]}}


if __name__ == "__main__":
    report = audit()
    (HERE / "block-density-rank-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"leading_matrices": [{key: value for key, value in matrix.items()
                                            if key != "integer_matrix"} for matrix in report["leading_matrices"]],
                      "refill_witnesses": [{key: value for key, value in witness.items() if key != "seed_hex"}
                                           for witness in report["refill_witnesses"]],
                      "excursion_witnesses": [{key: value for key, value in witness.items() if key != "seed_hex"}
                                              for witness in report["excursion_witnesses"]],
                      "constant_density_fixture": report["constant_density_fixture"]}), flush=True)
