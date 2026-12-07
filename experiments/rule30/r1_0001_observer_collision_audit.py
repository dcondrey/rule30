"""Exact finite-cone certificate for the eight-cell 0001 observer collision."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


PREFIX_WIDTH = 8
PREFIX = 20  # Sites 1,...,8, in that order: 00101000.
HORIZON = 20
CONE_WIDTH = HORIZON + 2  # Observer is site 2 at block times.


def packed_step(row: int, boundary: int) -> int:
    return ((row << 1) | boundary) ^ (row | (row >> 1))


def packed_observers(row: int, horizon: int) -> tuple[int, ...]:
    observations = []
    for t in range(horizon + 1):
        if t % 4 == 0:
            observations.append((row >> 1) & 1)
        if t < horizon:
            row = packed_step(row, int(t % 4 == 3))
    return tuple(observations)


def scalar_cone_observers(row: int, width: int, horizon: int) -> tuple[int, ...]:
    """Shrink each literal truth-table cone; never supply a right boundary."""
    cells = [(row >> i) & 1 for i in range(width)]
    observations = []
    for t in range(horizon + 1):
        if t % 4 == 0:
            assert len(cells) >= 2
            observations.append(cells[1])
        if t < horizon:
            boundary = int(t % 4 == 3)
            cells = [
                (30 >> (4 * (boundary if i == 0 else cells[i - 1])
                        + 2 * cells[i] + cells[i + 1])) & 1
                for i in range(len(cells) - 1)
            ]
    return tuple(observations)


def finite_witness(row: int, horizon: int = 24) -> dict:
    """Independent full finite-support evolution, including its expanding edge."""
    initial = row
    initial_width = row.bit_length()
    cells = {i + 1: (row >> i) & 1 for i in range(initial_width)}
    observations, prefixes, neighbours = [], [], []
    for t in range(horizon + 1):
        assert all(cells.get(i + 1, 0) == ((row >> i) & 1)
                   for i in range(initial_width + t))
        neighbours.append(cells.get(1, 0))
        if t % 4 == 0:
            observations.append(cells.get(2, 0))
            prefixes.append("".join(str(cells.get(i, 0)) for i in range(1, 9)))
        if t < horizon:
            boundary = int(t % 4 == 3)
            cells[0] = boundary
            cells = {
                i: (30 >> (4 * cells.get(i - 1, 0) + 2 * cells.get(i, 0)
                           + cells.get(i + 1, 0))) & 1
                for i in range(1, initial_width + t + 2)
            }
            row = packed_step(row, boundary)
    return {
        "packed_initial_row": initial,
        "initial_sites_1_through_13": "".join(str((initial >> i) & 1) for i in range(13)),
        "eight_cell_prefixes_at_block_times": prefixes,
        "observer_at_block_times": observations,
        "neighbour_times_0_through_24": "".join(map(str, neighbours)),
    }


def main() -> None:
    exterior_count = 1 << (CONE_WIDTH - PREFIX_WIDTH)
    one_counts = [0] * (HORIZON // 4 + 1)
    first_split_row = None
    history_counts: dict[str, int] = {}
    for exterior in range(exterior_count):
        row = PREFIX | (exterior << PREFIX_WIDTH)
        packed = packed_observers(row, HORIZON)
        assert packed == scalar_cone_observers(row, CONE_WIDTH, HORIZON)
        for k, bit in enumerate(packed):
            one_counts[k] += bit
        history = "".join(map(str, packed))
        history_counts[history] = history_counts.get(history, 0) + 1
        if packed[-1] and first_split_row is None:
            first_split_row = row

    assert one_counts == [0, 0, 0, 0, 0, 512]
    assert history_counts == {"000000": 15872, "000001": 512}
    assert first_split_row == 4372 == PREFIX + (1 << 8) + (1 << 12)

    single_bit_checks = []
    for index in range(PREFIX_WIDTH, CONE_WIDTH):
        row = PREFIX | (1 << index)
        observations = packed_observers(row, HORIZON)
        assert observations == scalar_cone_observers(row, CONE_WIDTH, HORIZON)
        assert observations == (0, 0, 0, 0, 0, 0)
        single_bit_checks.append(index + 1)

    witnesses = [finite_witness(row) for row in (PREFIX, first_split_row)]
    assert witnesses[0]["observer_at_block_times"] == [0, 0, 0, 0, 0, 0, 0]
    assert witnesses[1]["observer_at_block_times"] == [0, 0, 0, 0, 0, 1, 0]
    report = {
        "status": "PASS",
        "drive": "0001",
        "prefix_sites_1_through_8": "00101000",
        "complete_cone_width": CONE_WIDTH,
        "complete_exterior_assignments": exterior_count,
        "independent_scalar_cone_comparisons": exterior_count,
        "block_times": list(range(0, HORIZON + 1, 4)),
        "observer_one_counts": one_counts,
        "observer_history_counts": history_counts,
        "earliest_possible_observer_split_time": HORIZON,
        "single_added_bit_sites_checked": single_bit_checks,
        "witnesses": witnesses,
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "This eight-cell cylinder is not blocking; no all-width or actual-seed claim.",
    }
    output = Path(__file__).with_name("r1-0001-observer-collision-audit.json")
    output.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
