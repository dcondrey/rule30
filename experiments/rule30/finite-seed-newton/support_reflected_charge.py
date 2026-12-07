"""Test the existing support bank on minimally buffered saved core histories."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from sparse_core import CERTIFICATE, decode
from surplus_ancestry import ROWS
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def first_failure(row: int, horizon: int) -> dict:
    assert row & 3 == 2
    states = raw_orbit(row, horizon)
    caps = cap_states()
    stop = next((k for k, (debt, core) in enumerate(states)
                 if debt < 0 or core & 16383 in caps), None)
    last = horizon if stop is None else stop - 1
    units = [k for k in range(last) if states[k + 1][0] - states[k][0] == 1]
    a = row.bit_count()
    return {"raw_row": row, "sigma": normalize(row)[0], "initial_ones": a,
            "first_failed_endpoint": units[a] + 1 if len(units) > a else None,
            "first_game_exit": stop,
            "exit_kind": None if stop is None else "D<0" if states[stop][0] < 0 else "X",
            "unit_indices": units,
            "states": [[debt, str(core)] for debt, core in states[:(horizon + 1 if stop is None else stop + 1)]]}


def minimize(row: int, horizon: int) -> dict:
    original = row
    assert first_failure(row, horizon)["first_failed_endpoint"] is not None
    removed = []
    while True:
        for j in range(row.bit_length() - 1, 1, -1):
            if row >> j & 1:
                candidate = row ^ (1 << j)
                if first_failure(candidate, horizon)["first_failed_endpoint"] is not None:
                    removed.append(j)
                    row = candidate
                    break
        else:
            break
    report = first_failure(row, horizon)
    end = report["first_game_exit"]
    end = horizon if end is None else end
    assert numbered_raw_orbit(row, end) == raw_orbit(row, end)
    report.update(original_raw_row=original, removed_zero_based_bits=removed,
                  minimality="no one-bit deletion preserving head01 retains a counter within the same horizon",
                  independent_complete_replay=True)
    return report


def audit() -> dict:
    limits = {}
    sources = 0
    for level in decode(json.loads(CERTIFICATE.read_text())):
        for node in level:
            _, core = normalize(node.seed)
            limits[core] = max(limits.get(core, 0), node.block)
            sources += 1
    assert sources == 42158
    for row in ROWS:
        _, core = normalize(row)
        limits[core] = max(limits.get(core, 0), 100)
    caps = cap_states()
    inspected = 0
    unit_endpoints = 0
    record_minima = 0
    counter = None
    switches = []
    for initial, horizon in sorted(limits.items()):
        core = initial
        debt = minimum = units = 0
        p = initial.bit_count()
        events = []
        inspected += 1
        for k in range(horizon + 1):
            if core & 16383 in caps:
                break
            if k and change == 1:
                unit_endpoints += 1
                events.append({"source_index": k - 1, "units": units, "minimum": minimum,
                               "reflected_units": units + minimum})
                if units + minimum > p:
                    raw = assemble(-minimum, initial)
                    assert raw & 3 == 2 and raw.bit_count() == p - minimum
                    states = raw_orbit(raw, k)
                    assert min(d for d, _ in states) == 0
                    failure = first_failure(raw, k)
                    assert failure["first_failed_endpoint"] == k
                    counter = {"source_core": initial, "source_horizon": horizon,
                               "endpoint": k, "units": units, "minimum": minimum,
                               "initial_core_ones": p, "reflected_excess": units + minimum - p,
                               "raw_counter": raw, "minimized": minimize(raw, horizon)}
                    break
            if k == horizon:
                break
            old_resource = p - units - minimum
            before = debt
            old_minimum = minimum
            change, core = core_step(core)
            debt += change
            units += int(change == 1)
            minimum = min(minimum, debt)
            replenished = change == -1 and before == old_minimum
            assert p - units - minimum - old_resource == -int(change == 1) + int(replenished)
            record_minima += int(replenished)
        if initial in (1, 9, 4454, 3814):
            switches.append({"core": initial, "registered_horizon": horizon,
                             "last_checked_endpoint": k, "units": units, "minimum": minimum,
                             "initial_core_ones": p, "unit_events": events})
        if counter is not None:
            break
    return {"substance": "finite check of saved histories; no universal sign from absence",
            "saved_sources": sources, "distinct_registered_cores": len(limits),
            "inspected_cores": inspected, "x_free_unit_endpoints": unit_endpoints,
            "record_minimum_events": record_minima, "counter": counter, "switches": switches}


if __name__ == "__main__":
    report = audit()
    (HERE / "support-reflected-charge-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report), flush=True)
