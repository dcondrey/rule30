from __future__ import annotations

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
CAP_PATH = HERE.parents[4] / "experiments/rule30/safe-invariant-multi/caps.json"
DRIVE = (0, 0, 1, 1)
COLUMNS = (
    (0, 0, 1, 1),
    (0, 0, 0, 1),
    (0, 0, 0, 1),
    (0, 0, 1, 1),
    (0, 1, 0, 1),
    (1, 1, 0, 1),
    (0, 1, 1, 0),
)


def local(left, center, right):
    return left ^ (center | right)


def left_step(row, center):
    return (row >> 1) ^ (row | (row << 1)) ^ (center * (1 - (row & 1)))


def right_step(row, center):
    return ((row << 1) | center) ^ (row | (row >> 1))


def literal_right_step(row, center, width):
    return sum(
        local(center if j == 0 else (row >> (j - 1)) & 1,
              (row >> j) & 1, (row >> (j + 1)) & 1) << j
        for j in range(width)
    )


def verify():
    for row in range(256):
        for center in (0, 1):
            literal = sum(
                local((row >> (j + 1)) & 1, (row >> j) & 1,
                      center if j == 0 else (row >> (j - 1)) & 1) << j
                for j in range(9)
            )
            assert left_step(row, center) == literal

    guard_table = []
    for nibble in range(16):
        row, heads = nibble, []
        for center in DRIVE:
            heads.append(row & 1)
            row = left_step(row, center)
        if heads[2:] == [0, 1]:
            guard_table.append([nibble, heads, [heads[0], 1 ^ heads[1]]])
    assert [entry[0] for entry in guard_table] == [0, 2, 9, 15]

    left, right = 15, 9
    a_rows = []
    for t in range(7):
        center = DRIVE[t % 4]
        actual_next = local(left & 1, center, right & 1)
        assert (actual_next == DRIVE[(t + 1) % 4]) == (t < 6)
        a_rows.append({"t": t, "left": left, "right": right,
                       "left_head": left & 1, "right_head": right & 1,
                       "actual_next_center": actual_next})
        left, right = left_step(left, center), right_step(right, center)

    cap = next(cap for cap in json.loads(CAP_PATH.read_text()) if cap["name"] == "X")
    assert cap["window"] == 14
    states = set(cap["states"])
    assert 522 in states
    closure = {}
    for state in sorted(states):
        destinations = set()
        for exterior in range(16):
            row = state | (exterior << 14)
            trace = []
            for t, center in enumerate(DRIVE):
                trace.append(row & 1)
                width = 17 - t
                literal = literal_right_step(row, center, width)
                computed = right_step(row, center)
                assert literal == computed & ((1 << width) - 1)
                row = literal
            assert tuple(trace) == (0, 1, 1, 0)
            assert row in states
            destinations.add(row)
        closure[str(state)] = sorted(destinations)

    for j, column in enumerate(COLUMNS):
        right_column = COLUMNS[(j - 1) % 7]
        reconstructed = tuple(
            column[(t + 1) % 4] ^ (column[t] | right_column[t])
            for t in range(4)
        )
        assert reconstructed == COLUMNS[(j + 1) % 7]
    assert [COLUMNS[j % 7][0] for j in range(1, 8)] == [0, 0, 0, 0, 1, 0, 0]

    def initial(j):
        return int((-j) % 7 == 5) if j < 0 else int(j in (2, 4, 10))

    row = {j: initial(j) for j in range(-40, 41)}
    for t in range(25):
        assert row[0] == DRIVE[t % 4]
        for j in range(1, 12):
            assert row[-j] == COLUMNS[j % 7][t % 4]
        if t < 24:
            row = {j: local(row[j - 1], row[j], row[j + 1])
                   for j in range(min(row) + 1, max(row))}

    truncation_cases = []
    for cutoff in (4, 5, 6, 11, 12, 13):
        first_omitted = cutoff + 1 + (5 - (cutoff + 1)) % 7
        row = {j: initial(j) if j >= -cutoff else 0
               for j in range(-40, 41)}
        for t in range(first_omitted + 1):
            assert (row[0] == DRIVE[t % 4]) == (t < first_omitted)
            if t < first_omitted:
                row = {j: local(row[j - 1], row[j], row[j + 1])
                       for j in range(min(row) + 1, max(row))}
        truncation_cases.append({"cutoff": cutoff, "first_mismatch": first_omitted})

    return {
        "drive": list(DRIVE),
        "scope": "Exact local tables plus induction in constraint_relaxations.md; no fitting or horizon-based existence inference",
        "unconditional_guard_table": guard_table,
        "experiment_a": {"fixed_left": 15, "right_realizing_six_updates": 9,
                         "rows": a_rows, "first_impossible_update": 6},
        "experiment_b": {"fixed_right": 522, "left_spatial_period": 7,
                         "ones_at_left_distances_mod_7": [5],
                         "time_columns_from_center_leftward": COLUMNS,
                         "cap_closure": closure, "exterior_cases_per_state": 16,
                         "truncation_cases": truncation_cases},
        "checks": {"left_update_local_cases": 512, "cap_cases": 240,
                   "inverse_period_cases": 28, "independent_full_rule_steps": 24,
                   "exact_truncation_time_cases": len(truncation_cases)},
        "source_sha256": {
            "constraint_relaxations.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "constraint_relaxations.md": hashlib.sha256((HERE / "constraint_relaxations.md").read_bytes()).hexdigest(),
            str(CAP_PATH.relative_to(HERE.parents[4])): hashlib.sha256(CAP_PATH.read_bytes()).hexdigest(),
        },
    }


if __name__ == "__main__":
    result = verify()
    (HERE / "constraint_relaxations.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["checks"], sort_keys=True))
