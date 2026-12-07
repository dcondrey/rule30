"""Decide the registered support-charge falsifier on existing finite histories."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from sparse_core import CERTIFICATE, decode
from surplus_ancestry import ROWS
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    limits = {row: 100 for row in ROWS}
    for level in decode(json.loads(CERTIFICATE.read_text())):
        for node in level:
            limits[node.seed] = min(limits.get(node.seed, node.block), node.block)
    caps = cap_states()
    cases = []
    violations = []
    for row, limit in sorted(limits.items()):
        if row & 3 != 2:
            continue
        states = raw_orbit(row, limit)
        stop = next((k for k, (debt, core) in enumerate(states)
                     if debt < 0 or core & 16383 in caps), None)
        checked = limit if stop is None else stop
        last = checked - int(stop is not None)
        sigma, core = normalize(row)
        independent = row in ROWS
        if independent:
            assert numbered_raw_orbit(row, checked) == states[:checked + 1]
        allowance = row.bit_count()
        units = 0
        first = None
        for k in range(last + 1):
            if k:
                units += int(states[k][0] - states[k - 1][0] == 1)
            if units > allowance and first is None:
                first = k
        repeats = []
        if row in (1154, 18907394):
            repeats = [[states[k][0], states[k + 1][0]] for k in (6, 21)]
            assert repeats[0] == repeats[1]
        case = {"raw_row": row, "initial_ones": allowance, "sigma": sigma,
                "normalized_core": core, "registered_horizon": limit,
                "first_game_exit": stop, "checked_last_endpoint": last,
                "admissible_units": units, "first_support_charge_failure": first,
                "numbered_complete_replay": independent,
                "repeated_intervals_at_6_and_21": repeats}
        if first is not None:
            violations.append(case)
        cases.append(case)
    return {"substance": "certified finite computation; no universal support-charge sign",
            "distinct_registered_inputs": len(limits), "head01_inputs": len(cases),
            "violations": violations, "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "initial-support-unit-verification.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps({"registered_inputs": report["distinct_registered_inputs"],
                      "head01_inputs": report["head01_inputs"],
                      "violations": len(report["violations"]),
                      "least_violation": report["violations"][:1],
                      "numbered_complete_replays": sum(case["numbered_complete_replay"]
                                                       for case in report["cases"])}))
