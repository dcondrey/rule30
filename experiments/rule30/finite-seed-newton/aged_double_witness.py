"""Replay the least third-level physical ancestor of a double source."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from g_root_width import measure
from relay_debt import debt_orbit
from survivors import macro
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    exclusion = json.loads((HERE / "aged-double-exclusion-verification.json").read_text())
    parent = min(exclusion["levels"][2]["parents"])
    q = parent
    blocks = [q]
    for _ in range(3):
        q = macro(q)
        blocks.append(q)
    numbered = [sum(b << j for j, b in enumerate(row))
                for time, row in enumerate(numbered_rows(parent, 12, DRIVE)) if time % 4 == 0]
    assert numbered == blocks
    delta, child = core_step(q)
    assert delta == 2
    before, after = measure(q), measure(child)
    assert before["age"] == 3
    orbit = debt_orbit(q, 100)
    stop = next((k for k, (d, v) in enumerate(orbit)
                 if d < 0 or v & 16383 in cap_states()), None)
    horizon = 100 if stop is None else stop
    observed = orbit[:horizon + 1]
    independent = []
    for time, row in enumerate(numbered_rows(assemble(2, q), 4 * horizon, DRIVE)):
        if time % 4 == 0:
            layers, core = normalize(sum(b << j for j, b in enumerate(row)))
            independent.append((layers - 2, core))
    assert independent == list(observed)
    cone = max(18 + 7 * d + 4 * n for n, (d, _) in enumerate(observed[:-1]))
    if observed[-1][0] >= 0:
        cone = max(cone, 14 + 7 * observed[-1][0] + 4 * horizon)
    return {"substance": "certified finite computation", "least_physical_parent": parent,
            "physical_blocks": blocks, "source": before, "successor": after,
            "age_drop": before["age"] - after["age"],
            "affine_vector_A_K_C_M": [-10, before["age"] - after["age"], 2, 0],
            "orbit": [list(state) for state in observed], "first_game_exit": stop,
            "exit_kind": "uncaptured horizon" if stop is None else "negative" if observed[-1][0] < 0 else "X",
            "historical_guard_cells": cone}


if __name__ == "__main__":
    report = audit()
    (HERE / "aged-double-witness-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
