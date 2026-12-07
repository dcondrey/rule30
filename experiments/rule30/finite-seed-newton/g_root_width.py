"""Test the finite physical-G root width on complete debt histories."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, inverse_history, stopping_witness


HERE = Path(__file__).resolve().parent


def numbered_predecessor(row: int, wall: int) -> int | None:
    if row == 0:
        return 0 if wall == 0 else None
    width = row.bit_length()
    cells = [0] * (width - 1)
    for i in range(width - 1, 0, -1):
        center = cells[i] if i < len(cells) else 0
        right = cells[i + 1] if i + 1 < len(cells) else 0
        desired = row >> i & 1
        choices = [left for left in (0, 1)
                   if (30 >> (4 * left + 2 * center + right) & 1) == desired]
        assert len(choices) == 1
        cells[i - 1] = choices[0]
    center = cells[0] if cells else 0
    right = cells[1] if len(cells) > 1 else 0
    if (30 >> (4 * wall + 2 * center + right) & 1) != row & 1:
        return None
    return sum(bit << i for i, bit in enumerate(cells))


def numbered_G_predecessor(row: int) -> int | None:
    output = row
    for wall in reversed(DRIVE):
        row = numbered_predecessor(row, wall)
        if row is None:
            return None
    image = list(numbered_rows(row, 4, DRIVE))[-1]
    assert sum(bit << j for j, bit in enumerate(image)) == output
    return row


def eta(row: int) -> int:
    return row.bit_length() if row else -2


def ancestry(row: int) -> list[int]:
    history = [row]
    while True:
        source = numbered_G_predecessor(history[-1])
        established = inverse_history(history[-1], 1)
        assert source == (None if established is None else established[0])
        if source is None:
            break
        assert eta(history[-1]) == eta(source) + 4
        history.append(source)
    assert len(history) - 1 <= (eta(row) + 2) // 4
    return history


def measure(row: int) -> dict:
    history = ancestry(row)
    return {"row": row, "eta": eta(row), "age": len(history) - 1,
            "ancestry": history, "potential": eta(row) - 4 * (len(history) - 1) + 2}


def verify() -> dict:
    image_zero = list(numbered_rows(0, 4, DRIVE))[-1]
    assert sum(bit << j for j, bit in enumerate(image_zero)) == 2
    values = [measure(row) for row in (0, 2, 34, 18, 310, 138, 16, 2050)]
    lookup = {entry["row"]: entry for entry in values}
    assert (lookup[18]["age"], lookup[310]["age"]) == (0, 1)
    assert (lookup[138]["age"], lookup[16]["age"], lookup[2050]["age"]) == (1, 0, 2)
    assert lookup[138]["potential"] == 6 and lookup[16]["potential"] == 7
    cases = []
    for seed in (18, 138, 4454, 3814):
        orbit = list(debt_orbit(seed, 100))
        stop = next((k for k, (d, v) in enumerate(orbit)
                     if d < 0 or v & 16383 in cap_states()), None)
        horizon = 100 if stop is None else stop
        observed = orbit[:horizon + 1]
        numbered = []
        for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * horizon, DRIVE)):
            if time % 4:
                continue
            layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
            numbered.append((layers - 2, core))
        assert numbered == observed
        measurements = [measure(core) for _, core in observed]
        violation = None
        for k in range(horizon):
            if observed[k + 1][0] < 0 or observed[k + 1][1] & 16383 in cap_states():
                break
            change = observed[k + 1][0] - observed[k][0]
            increment = measurements[k + 1]["potential"] - measurements[k]["potential"]
            if increment > (-1 if change > 0 else 0):
                violation = {"transition": [k, k + 1], "delta": change,
                             "potential_increment": increment,
                             "before": measurements[k], "after": measurements[k + 1]}
                break
        cases.append({"seed": seed, "orbit": [list(state) for state in observed],
                      "measurements": measurements, "first_violation": violation,
                      "first_game_exit": stop})
    extensions = []
    for bit in (30, 90):
        seed = 138 | (1 << bit)
        orbit = debt_orbit(seed, 3)
        assert [d for d, _ in orbit] == [0, 1, 0, 0]
        assert all(v & 16383 not in cap_states() for _, v in orbit[:-1])
        assert orbit[-1][1] & 16383 in cap_states()
        extensions.append({"seed": seed, "source": measure(seed),
                           "unit_successor": measure(orbit[1][1])})
    raw = stopping_witness(138, 101)
    assert (raw.kind, raw.block) == ("cap", 3)
    return {"substance": "certified finite computation", "basic_rows": values,
            "cases": cases, "unit_refill_seed": 138, "unit_refill": 1,
            "first_X": 3, "capture_cone_bits": 30, "extensions": extensions,
            "affine_zero_increment": [4, -1], "affine_unit_increment": [-3, 1]}


if __name__ == "__main__":
    report = verify()
    (HERE / "g-root-width-counterexample.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"unit_refill": report["unit_refill"],
                      "violations": [{"seed": case["seed"], "first": case["first_violation"]}
                                     for case in report["cases"]],
                      "extension_unit_increments": [entry["unit_successor"]["potential"]
                                                     - entry["source"]["potential"]
                                                     for entry in report["extensions"]]}))
