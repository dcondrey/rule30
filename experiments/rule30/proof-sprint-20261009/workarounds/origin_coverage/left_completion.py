from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRIVE = (0, 0, 1, 1)


def completion(e, depth):
    duration = 4 * len(e)
    columns = [[DRIVE[t % 4] for t in range(duration)],
               [e[t // 4] if t % 4 == 0 else int(t % 4 == 3)
                for t in range(duration - 1)]]
    for _ in range(2, depth + 1):
        a, b = columns[-1], columns[-2]
        columns.append([a[t + 1] ^ (a[t] | b[t]) for t in range(len(a) - 1)])
    return columns


def seed_response(seed, blocks):
    row, values = seed, []
    for _ in range(blocks):
        values.append(row & 1)
        for boundary in DRIVE:
            row = ((row << 1) | boundary) ^ (row | (row >> 1))
    return values


def main():
    entries = []
    for word in range(32):
        e = [(word >> k) & 1 for k in range(5)]
        entries.append({"e": e, "column_minus_14_phase_3": completion(e, 14)[14][3]})
    values = seed_response(94, 8)
    columns = completion(values, 20)
    initial_left = sum(columns[j][0] << (20 - j) for j in range(1, 21))
    initial = initial_left + (94 << 21)
    history = [initial]
    for _ in range(20):
        row = history[-1]
        history.append((row << 2) ^ ((row << 1) | row))
    assert all((row >> (20 + t)) & 1 == DRIVE[t % 4] for t, row in enumerate(history))
    assert (history[3] >> 9) & 1 == 0
    data = {"seven_column_identity_inputs": list(range(8)),
            "depth_14_table": entries,
            "arbitrary_e_counterexample": [0, 1, 0, 0, 0],
            "legal_right_seed": 94, "legal_e": values,
            "finite_full_row": {"initial_bit_zero_position": -20,
                                "initial_window": 28,
                                "rows_hex": [hex(row) for row in history],
                                "center_matching_through": 20,
                                "zero_witness_position": -14, "zero_witness_time": 3},
            "scope": "Finite nonsingleton full-row counterexample to the repeated forced-pin lemma; no infinite compatibility claim"}
    (HERE / "left_completion.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"legal_e_prefix": values[:5], "pin_at_minus_14_time_3": 0,
                      "finite_full_initial_integer": str(initial),
                      "center_matching_through": 20, "singleton_origin": False}))


if __name__ == "__main__":
    main()
