from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from constraint_relaxations import DRIVE, left_step, local, right_step


HERE = Path(__file__).resolve().parent
PROFILES = {
    "pre": ("0000", ("0011", "0101", "1101", "0110", "0011", "0001", "0001")),
    "zero": ("0100", ("0011", "0001", "0001", "0011", "0101", "1101", "0110")),
    "one": ("1100", ("0011", "1001", "1000", "1000", "1001", "1010", "1110")),
}
TEMPLATES = {name: tuple(int(columns[j % 7][0]) for j in range(1, 8))
             for name, (_, columns) in PROFILES.items()}


def mismatch(row, template):
    for j in range(1, row.bit_length() + 8):
        if (row >> (j - 1)) & 1 != template[(j - 1) % 7]:
            return j
    raise AssertionError("Every template has a one in each seven-cell period")


def initial_left(center, right):
    horizon = len(center) - 1
    heads = []
    for c in center[:-1]:
        heads.append(right & 1)
        right = right_step(right, c)
    columns = [list(center)]
    columns.append([center[t + 1] ^ (center[t] | heads[t])
                    for t in range(horizon)])
    for j in range(2, horizon + 1):
        current, neighbor = columns[-1], columns[-2]
        columns.append([current[t + 1] ^ (current[t] | neighbor[t])
                        for t in range(len(current) - 1)])
    return sum(columns[j][0] << (j - 1) for j in range(1, horizon + 1))


def actual_center(left, right, center, horizon):
    extent = max(horizon, left.bit_length(), right.bit_length()) + 1
    row = {j: ((left >> (-j - 1)) & 1 if j < 0 else
               (right >> (j - 1)) & 1 if j > 0 else center)
           for j in range(-extent, extent + 1)}
    trace = [center]
    for _ in range(horizon):
        row = {j: local(row[j - 1], row[j], row[j + 1])
               for j in range(min(row) + 1, max(row))}
        trace.append(row[0])
    return trace


def verify():
    expected_pairs = {(0, 2), (2, 0), (15, 1), (15, 3)}
    for left in range(16):
        for right in range(64):
            trace = actual_center(left, right, 0, 4)
            assert (trace == [0, 0, 1, 1, 0]) == ((left, right & 3) in expected_pairs)

    transitions = {p: set() for p in range(4)}
    traces = {p: set() for p in range(4)}
    for right in range(64):
        p, heads = right & 3, []
        for c in DRIVE:
            heads.append(right & 1)
            right = right_step(right, c)
        transitions[p].add(right & 3)
        traces[p].add(tuple(heads))
    assert transitions == {0: {0, 1, 2, 3}, 1: {2, 3}, 2: {2, 3}, 3: {1, 3}}
    assert traces[1] == traces[3] == {(1, 1, 1, 0)}
    assert traces[2] == {(0, 1, 1, 0)}
    assert all(heads[:2] == (0, 0) for heads in traces[0])

    for name, (masked, text_columns) in PROFILES.items():
        columns = [tuple(map(int, column)) for column in text_columns]
        assert columns[0] == DRIVE
        assert columns[1] == tuple(DRIVE[(t + 1) % 4] ^ DRIVE[t] ^ int(masked[t])
                                   for t in range(4))
        for j in range(1, 8):
            current, neighbor = columns[j % 7], columns[(j - 1) % 7]
            assert columns[(j + 1) % 7] == tuple(
                current[(t + 1) % 4] ^ (current[t] | neighbor[t]) for t in range(4))
        assert TEMPLATES[name] == tuple(int(text_columns[j % 7][0]) for j in range(1, 8))

    samples = {0, 1, 2, 9, 15, 16, 31, 128, 511}
    for template in TEMPLATES.values():
        for cutoff in (6, 7, 8, 13, 14, 15):
            samples.add(sum(template[j % 7] << j for j in range(cutoff)))
    distances = []
    for left in sorted(samples):
        for name, template in TEMPLATES.items():
            distance = mismatch(left, template)
            row = left
            for t in range(distance):
                masked = DRIVE[(t + 1) % 4] ^ DRIVE[t % 4] ^ (row & 1)
                assert (masked == int(PROFILES[name][0][t % 4])) == (t < distance - 1)
                row = left_step(row, DRIVE[t % 4])
            distances.append({"left": left, "profile": name, "first_difference": distance})

    inverse_cases = 0
    for right in (0, 9, 522):
        prefixes = set()
        for future in range(32):
            center = [0] + [(future >> t) & 1 for t in range(5)]
            left = initial_left(center, right)
            assert actual_center(left, right, 0, 5) == center
            prefixes.add(left)
            inverse_cases += 1
        assert len(prefixes) == 32

    exclusion_examples = []
    for right, profile in ((522, "zero"), (4176, "pre")):
        for left in (0, 2, 9, 15, 16, 128, 129):
            distance = mismatch(left, TEMPLATES[profile])
            trace = actual_center(left, right, 0, distance)
            assert trace[:-1] == [DRIVE[t % 4] for t in range(distance)]
            assert trace[-1] != DRIVE[distance % 4]
            exclusion_examples.append({"left": left, "right": right, "first_failure": distance})

    preserved = (
        "constraint_relaxations.py", "constraint_relaxations.md", "constraint_relaxations.json",
        "witness_structure_obstruction.json", "phase_extension_verification.json",
        "extension_obstruction.json",
    )
    sources = (Path(__file__).name, "constraint_relaxations_strengthening.md")
    return {
        "scope": "Finite local identities and regression checks for the proved lemmas; no coefficient search or longer-word census",
        "coupled_macro_pairs": sorted(expected_pairs),
        "right_two_bit_transitions": {p: sorted(v) for p, v in transitions.items()},
        "right_head_traces": {p: sorted(v) for p, v in traces.items()},
        "profiles": {name: {"masked_response": masked, "columns": columns,
                             "left_spatial_period": TEMPLATES[name]}
                     for name, (masked, columns) in PROFILES.items()},
        "first_difference_checks": distances,
        "exact_failure_examples": exclusion_examples,
        "checks": {"coupled_local_cones": 1024, "right_transition_cones": 64,
                   "inverse_profile_identities": 96, "coding_examples": len(distances),
                   "finite_inverse_cases": inverse_cases, "exact_failure_cases": len(exclusion_examples)},
        "preserved_artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                                      for name in preserved},
        "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources},
    }


if __name__ == "__main__":
    result = verify()
    (HERE / "constraint_relaxations_strengthening.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result["checks"], sort_keys=True))
