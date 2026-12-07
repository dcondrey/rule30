"""Use the certified initial-double cones to decide the existing small domain."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    inverse = json.loads((HERE / "aged-double-exclusion-verification.json").read_text())
    finite = json.loads((HERE / "initial-unit-budget-decision.json").read_text())
    assert finite["input_width"] == 15 and finite["horizon"] == 53
    assert finite["decision"]["counterexample"] is None
    assert finite["decision"]["horizon_exits"] == 0
    groups = [inverse["source_selectors"]] + [level["parents"] for level in inverse["levels"][:3]]
    candidates = {}
    prefixes = []
    for j, sources in enumerate(groups):
        small = [v for v in sources if v < 1 << 15]
        proper = [v for v in small if v & 3 == 2 and v & 127 != 2]
        kept = []
        for seed in proper:
            prefix = debt_orbit(seed, j + 1)
            changes = [prefix[k + 1][0] - prefix[k][0] for k in range(j + 1)]
            if changes != [0] * j + [2]:
                continue
            if any(v & 16383 in cap_states() for _, v in prefix):
                continue
            kept.append(seed)
            assert seed not in candidates
            candidates[seed] = j
        prefixes.append({"first_double_index": j, "physical_parent_count": len(sources),
                         "below_2_to_15": small, "normalized_initial_01": proper,
                         "actual_first_double_candidates": kept})
    cases = []
    failures = []
    for seed, j in sorted(candidates.items()):
        orbit = debt_orbit(seed, 53)
        stop = next(k for k, (d, v) in enumerate(orbit)
                    if d < 0 or v & 16383 in cap_states())
        observed = orbit[:stop + 1]
        independent = []
        for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * stop, DRIVE)):
            if time % 4 == 0:
                layers, v = normalize(sum(bit << q for q, bit in enumerate(row)))
                independent.append((layers - 2, v))
        assert independent == list(observed)
        units = entries = 0
        first_failure = None
        first_uncredited_failure = None
        bank = []
        for n, (debt, core) in enumerate(observed[:-1]):
            if n:
                units += debt - observed[n - 1][0] == 1
                entries += observed[n - 1][0] == 1 and debt == 0
            assert 4 * units <= seed.bit_length()
            if entries > units and first_uncredited_failure is None:
                first_uncredited_failure = n
            if 4 * entries > seed.bit_length() and first_failure is None:
                first_failure = n
                failures.append(seed)
            bank.append({"index": n, "units": units, "entries": entries})
        cases.append({"seed": seed, "first_double_index": j, "first_game_exit": stop,
                      "first_entry_budget_failure": first_failure,
                      "first_uncredited_failure": first_uncredited_failure,
                      "historical_guard_cells": max(
                          max(18 + 7 * d + 4 * k for k, (d, _) in enumerate(observed[:-1])),
                          14 + 7 * observed[-1][0] + 4 * stop),
                      "orbit": [list(state) for state in observed], "bank": bank})
    uncredited = [case["seed"] for case in cases if case["first_uncredited_failure"] is not None]
    return {"substance": "certified finite computation using complete established cones",
            "initial_width_bound": 15, "prefix_classes": prefixes, "cases": cases,
            "least_uncredited_bank_counterexample": min(uncredited) if uncredited else None,
            "least_entry_counterexample": min(failures) if failures else None}


if __name__ == "__main__":
    report = audit()
    (HERE / "entry-budget-15-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report))
