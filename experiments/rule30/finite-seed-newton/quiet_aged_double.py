"""Filter the complete existing age-three double cones by quiet zero steps."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    saved = json.loads((HERE / "aged-double-exclusion-verification.json").read_text())
    level = saved["levels"][2]
    assert level["input_cells"] == 30 and level["physical_blocks"] == 3
    assert len(level["parents"]) == 7808
    assert saved["first_empty_depth"] == 4
    normalized = []
    realizing = []
    head01_count = 0
    for seed in level["parents"]:
        physical = []
        packed = seed
        for time, row in enumerate(numbered_rows(seed, 12, DRIVE)):
            if time:
                packed = ((packed << 1) | DRIVE[(time - 1) % 4]) ^ (packed | (packed >> 1))
            assert packed == sum(bit << j for j, bit in enumerate(row))
            if time % 4 == 0:
                physical.append(packed)
        assert physical[-1] & ((1 << 18) - 1) in saved["source_selectors"]
        bits = [(seed >> j) & 1 for j in range(7)]
        proper = bits[:2] == [0, 1] and bits != [0, 1, 0, 0, 0, 0, 0]
        assert proper == (seed & 3 == 2 and normalize(seed) == (0, seed))
        head01_count += bits[:2] == [0, 1]
        if not proper:
            continue
        normalized.append(seed)
        if any(normalize(row) != (0, row) or row & 3 != 2 for row in physical):
            continue
        orbit = debt_orbit(seed, 4)
        assert [debt for debt, _ in orbit] == [0, 0, 0, 0, 2]
        assert [core for _, core in orbit[:4]] == physical
        assert all(core & 16383 not in cap_states() for _, core in orbit[:-1])
        realizing.append(seed)
    least = min(realizing) if realizing else None
    witness = None
    if least is not None:
        observed = debt_orbit(least, 100)
        stop = next((k for k, (debt, core) in enumerate(observed)
                     if debt < 0 or core & 16383 in cap_states()), None)
        end = stop if stop is not None else 100
        independent = []
        for time, row in enumerate(numbered_rows(assemble(2, least), 4 * end, DRIVE)):
            if time % 4 == 0:
                layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
                independent.append((layers - 2, core))
        assert independent == list(observed[:end + 1])
        witness = {"seed": least, "width": least.bit_length(), "first_exit": stop,
                   "exit_kind": ("X" if observed[end][1] & 16383 in cap_states() else "negative")
                   if stop is not None else "uncaptured_horizon",
                   "orbit": [list(state) for state in observed[:end + 1]]}
    return {"substance": "certified finite computation using an established complete inverse cone",
            "input_cells": 30, "physical_parent_count": 7808,
            "physical_head01_count": head01_count,
            "normalized_initial_01": normalized, "realizing_prefixes": realizing,
            "word": [0, 0, 0, 2], "witness": witness}


if __name__ == "__main__":
    report = audit()
    (HERE / "quiet-aged-double-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"physical_parent_count": report["physical_parent_count"],
                      "physical_head01_count": report["physical_head01_count"],
                      "initial_01_count": len(report["normalized_initial_01"]),
                      "realizing_count": len(report["realizing_prefixes"])}))
    if report["witness"] is not None:
        witness = report["witness"]
        print(json.dumps({key: witness[key] for key in ("seed", "width", "first_exit", "exit_kind")}))
        print(json.dumps(witness["orbit"][:5]))
