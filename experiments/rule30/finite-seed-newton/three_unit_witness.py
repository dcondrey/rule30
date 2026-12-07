"""Independently minimize and replay the three-unit counterexample."""

from __future__ import annotations

import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from relay_noncrossing import compile_program
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    seed = 130954
    with TemporaryDirectory(prefix="rule30-three-units-") as directory:
        executable = Path(directory) / "checker"
        compile_program("check_min_three_units.c", executable)
        run = subprocess.run([str(executable)], input=struct.pack("<15I", *sorted(cap_states())),
                             capture_output=True, check=True)
    minimum = json.loads(run.stdout)
    assert minimum["least_seed"] == seed
    orbit = debt_orbit(seed, 100)
    stop = next((k for k, (d, core) in enumerate(orbit)
                 if d < 0 or core & 16383 in cap_states()), None)
    horizon = 100 if stop is None else stop
    observed = orbit[:horizon + 1]
    numbered = []
    for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * horizon, DRIVE)):
        if time % 4 == 0:
            layers, core = normalize(sum(b << j for j, b in enumerate(row)))
            numbered.append((layers - 2, core))
    assert numbered == list(observed)
    assert [d for d, _ in observed[:4]] == [0, 1, 2, 3]
    units = 0
    bank = []
    for n, (d, core) in enumerate(observed):
        if d < 0 or core & 16383 in cap_states():
            break
        if n:
            units += d - observed[n - 1][0] == 1
        bank.append(seed.bit_length() // 4 - units)
    cone = max(18 + 7 * d + 4 * n for n, (d, _) in enumerate(observed[:-1]))
    if observed[-1][0] >= 0:
        cone = max(cone, 14 + 7 * observed[-1][0] + 4 * horizon)
    return {"substance": "certified finite computation", "seed": seed,
            "minimum": minimum, "orbit": [list(state) for state in observed],
            "first_game_exit": stop,
            "exit_kind": "uncaptured horizon" if stop is None else "negative" if observed[-1][0] < 0 else "X",
            "historical_guard_cells": cone, "admissible_units": units,
            "initial_width_unit_bank": bank}


if __name__ == "__main__":
    report = audit()
    (HERE / "three-unit-witness-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
