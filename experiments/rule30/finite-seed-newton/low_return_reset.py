"""Confront the charged suffix-clock restart with its existing finite witness."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from relay_debt import debt_orbit
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
SEED = 562918
B = 65051
C = 18214697
K = 18149646


def clock(row: int) -> int:
    sigma, _ = normalize(row)
    return B * sigma + C * (row.bit_length() // 4) + K


def bank(row: int, horizon: int = 100) -> dict:
    assert row & 3 == 2
    states = raw_orbit(row, horizon)
    stop = next((k for k, (d, v) in enumerate(states) if d < 0 or v & 16383 in cap_states()), None)
    end = stop if stop is not None else horizon
    assert numbered_raw_orbit(row, end) == states[:end + 1]
    units = 0
    failure = None
    for n, (d, v) in enumerate(states[:end + 1]):
        if d < 0 or v & 16383 in cap_states():
            break
        if n:
            units += d - states[n - 1][0] == 1
        if 4 * units > row.bit_length() and failure is None:
            failure = n
    return {"raw_row": row, "sigma": normalize(row)[0], "physical_width": row.bit_length(),
            "first_game_exit": stop,
            "exit_kind": ("negative" if states[end][0] < 0 else "X") if stop is not None else "uncaptured_horizon",
            "admissible_units": units, "first_bank_failure": failure,
            "orbit": [list(state) for state in states[:end + 1]]}


def audit() -> dict:
    original = bank(SEED)
    states = tuple(tuple(state) for state in original["orbit"])
    assert [d for d, _ in states[:5]] == [0, 1, 2, 2, 1]
    tau = next(n for n in range(3, len(states)) if states[n][0] == 1)
    assert tau == 4
    width = SEED.bit_length()
    child = assemble(states[2][0] - 2, states[2][1])
    returned = assemble(1, states[tau][1])
    assert child.bit_length() == width - 6
    assert returned.bit_length() == width + 4 * tau
    units_spent = sum(states[k + 1][0] - states[k][0] == 1 for k in range(2))
    assert units_spent + child.bit_length() // 4 <= width // 4
    old_bank = bank(child)
    new_bank = bank(returned)
    assert old_bank["first_game_exit"] == tau - 2 and old_bank["exit_kind"] == "negative"
    assert new_bank["first_game_exit"] is not None
    assert old_bank["first_bank_failure"] is None and new_bank["first_bank_failure"] is None
    assert tuple(tuple(state) for state in old_bank["orbit"]) == tuple((d - 2, v) for d, v in states[2:tau + 1])
    assert tuple(tuple(state) for state in new_bank["orbit"]) == states[tau:]
    old_value = clock(child) - 1 - (tau - 1 - 2)
    new_value = clock(returned) - 1
    assert old_value >= 0 and new_value >= 0
    increment = new_value - old_value
    allowance_increment = tau + (2 if width % 4 in (0, 1) else 1)
    expected = B * (3 - states[2][0]) + C * allowance_increment + tau - 3
    assert increment == expected > 0

    stop = original["first_game_exit"]
    assert stop is not None and original["exit_kind"] == "X"
    guard = max(max(18 + 7 * d + 4 * k for k, (d, _) in enumerate(states[:stop])),
                14 + 7 * states[stop][0] + 4 * stop)
    assert guard >= width
    extensions = []
    for position in (guard, guard + 20):
        extended = SEED | (1 << position)
        orbit = debt_orbit(extended, stop)
        assert numbered_raw_orbit(extended, stop) == orbit
        assert [d for d, _ in orbit] == [d for d, _ in states]
        assert all(v & ((1 << 18) - 1) == states[k][1] & ((1 << 18) - 1)
                   for k, (_, v) in enumerate(orbit[:-1]))
        assert orbit[-1][1] & 16383 == states[-1][1] & 16383
        assert all(v & 16383 not in cap_states() for _, v in orbit[:-1])
        assert orbit[-1][1] & 16383 in cap_states()
        extensions.append({"added_bit": position, "seed": extended,
                           "initial_width": extended.bit_length(), "first_X": stop,
                           "final_complete_core": orbit[-1][1]})
    return {"substance": "certified finite computation; reset formula and cylinder are separate proofs",
            "seed": SEED, "original": original, "cut_index": 2, "unit_charge": units_spent,
            "first_debt1_return": tau, "old_child": old_bank, "returned_row": new_bank,
            "old_clock_constant": clock(child), "new_clock_constant": clock(returned),
            "old_value_before_return": old_value, "new_value_at_return": new_value,
            "reset_increment": increment,
            "death_cylinder": {"guard_cells": guard, "first_X": stop,
                               "steps_after_return": stop - tau, "extensions": extensions}}


if __name__ == "__main__":
    report = audit()
    (HERE / "low-return-reset-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("seed", "first_debt1_return", "old_clock_constant",
                      "new_clock_constant", "old_value_before_return", "new_value_at_return", "reset_increment")}))
    print(json.dumps(report["death_cylinder"]))
    print(json.dumps(report["original"]["orbit"][:5]))
