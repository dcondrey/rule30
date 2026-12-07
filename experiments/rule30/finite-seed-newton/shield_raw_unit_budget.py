"""Decide all buffers of the existing complete width-eight shield cores."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from raw_parent_reduction import numbered_raw_orbit, quiet_parent, raw_orbit
from relay_debt import Shield, core_width, debt_orbit, verify_shields
from zero_suffix import Stop, cap_states


HERE = Path(__file__).resolve().parent


def first_counter(row: int, states: tuple[tuple[int, int], ...]) -> tuple[int, int] | None:
    units = 0
    for k, (debt, core) in enumerate(states):
        if debt < 0 or core & 16383 in cap_states():
            break
        if k:
            units += debt - states[k - 1][0] == 1
        if 4 * units > row.bit_length():
            return k, units
    return None


def audit() -> dict:
    saved = json.loads((HERE / "relay-shield-certificate.json").read_text())
    assert (saved["initial_core_width_limit"], saved["shield_layers"]) == (8, 6)
    shields = tuple(Shield(entry["core"], Stop(**{**entry["stop"], "seed": int(entry["stop"]["seed"])}))
                    for entry in saved["shields"])
    checked = verify_shields(shields, 8, 6)
    assert checked["complete_normalized_cores"] == 254
    records = []
    failures = []
    endpoint_count = 0
    for shield in shields:
        core = shield.core
        cap = shield.stop.block
        assert shield.stop.kind == "cap" and cap <= 66
        states = debt_orbit(core, cap)
        assert states[-1][1] & 16383 in cap_states()
        assert all(v & 16383 not in cap_states() for _, v in states[:-1])
        floor_debt = 0
        units = 0
        worst = None
        for n, (debt, _) in enumerate(states[:-1]):
            endpoint_count += 1
            floor_debt = min(floor_debt, debt)
            if n:
                units += debt - states[n - 1][0] == 1
            sigma = max(int(core & 3 != 2), -floor_debt)
            raw = assemble(sigma, core)
            assert raw & 3 == 2 and normalize(raw) == (sigma, core)
            assert all(sigma + d >= 0 for d, _ in states[:n + 1])
            slack = raw.bit_length() - 4 * units
            point = {"endpoint": n, "sigma": sigma, "raw_row": raw,
                     "physical_width": raw.bit_length(), "units": units, "slack": slack}
            if worst is None or slack < worst["slack"]:
                worst = point
            if slack < 0:
                failures.append({"core": core, "cap_bound": cap, **point})
        records.append({"core": core, "first_core_X": cap, "worst_critical_case": worst})

    witness = None
    if failures:
        minimum = min(failures, key=lambda case: (case["raw_row"], case["endpoint"]))
        row = minimum["raw_row"]
        cap_bound = minimum["cap_bound"]
        current = raw_orbit(row, cap_bound)
        violation = first_counter(row, current)
        assert violation is not None and violation[0] <= minimum["endpoint"]
        first_exit = next(k for k, (debt, core) in enumerate(current)
                          if debt < 0 or core & 16383 in cap_states())
        assert numbered_raw_orbit(row, first_exit) == current[:first_exit + 1]
        descent = []
        while True:
            parent = quiet_parent(row)
            if parent is None:
                break
            parent_states = raw_orbit(parent, violation[0] + 1)
            assert parent_states[1:] == current[:violation[0] + 1]
            parent_counter = first_counter(parent, parent_states)
            assert parent_counter is not None and parent_counter[0] <= violation[0]
            assert parent.bit_length() == row.bit_length() - 4
            descent.append({"child": row, "parent": parent, "child_counter": violation[0],
                            "parent_counter": parent_counter[0]})
            row = parent
            violation = parent_counter
            cap_bound += 1
            current = raw_orbit(row, cap_bound)
        exit_index = next(k for k, (debt, core) in enumerate(current)
                          if debt < 0 or core & 16383 in cap_states())
        assert numbered_raw_orbit(row, exit_index) == current[:exit_index + 1]
        sigma, core = normalize(row)
        witness = {"class_minimum": minimum, "root_raw_row": row, "root_sigma": sigma,
                   "root_core": core, "root_physical_width": row.bit_length(),
                   "first_unit_counter": violation[0], "units_at_counter": violation[1],
                   "first_game_exit": exit_index,
                   "exit_kind": "X" if current[exit_index][1] & 16383 in cap_states() else "negative",
                   "descent": descent, "orbit": [list(state) for state in current[:exit_index + 1]],
                   "sigma0_counter": sigma == 0}
    negative_images = []
    for shield in shields:
        source = shield.core
        change, child = core_step(source)
        assert (change == -1) == (source & 3 != 2)
        if change != -1:
            continue
        assert normalize(child) == (0, child) and child & 3 == 2
        assert child.bit_length() == core_width(source) + 11
        parent = assemble(1, source)
        assert quiet_parent(child) == parent
        assert parent.bit_length() + 4 == child.bit_length()
        bound = parent.bit_length() // 4
        assert bound == child.bit_length() // 4 - 1
        negative_images.append({"source_core": source, "child_core": child,
                                "child_width": child.bit_length(),
                                "raw_parent": parent, "parent_width": parent.bit_length(),
                                "inherited_sigma0_unit_bound": bound})
    assert len(negative_images) == len({case["child_core"] for case in negative_images}) == 192
    assert max(case["child_width"] for case in negative_images) == 19
    return {"substance": "certified finite decision over an established complete cap table",
            "core_width_bound": 8, "normalized_core_count": 254,
            "critical_endpoint_count": endpoint_count, "failure_count": len(failures),
            "cases": records, "witness": witness,
            "negative_image_corollary": {"source_count": len(negative_images),
                                          "maximum_child_width": 19,
                                          "instances": negative_images}}


if __name__ == "__main__":
    report = audit()
    (HERE / "shield-raw-unit-budget-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("normalized_core_count", "critical_endpoint_count",
                                                "failure_count", "witness")}))
