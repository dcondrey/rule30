"""Check unit plateaus of the full initial-control admissibility function."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from unit_deletion_signature import independent
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


def cube(seed: int) -> dict:
    ones = [bit for bit in range(seed.bit_length()) if seed >> bit & 1]
    tables = [[] for _ in range(23)]
    controls = []
    caps = cap_states()
    for mask in range(1 << len(ones)):
        row = sum(1 << bit for column, bit in enumerate(ones) if mask >> column & 1)
        states = independent(row, 22)
        live = True
        first = None
        for k, (debt, core) in enumerate(states):
            live = live and debt >= 0 and core & 16383 not in caps
            tables[k].append(int(live))
            if first is None and not live:
                first = k
        controls.append({"mask": mask, "seed": row, "initial_sigma": normalize(row)[0],
                         "first_exit": first, "states": [[d, str(c)] for d, c in states]})
    return {"seed": seed, "one_positions": ones, "truth_B": tables, "controls": controls}


def audit() -> dict:
    decision = json.loads((HERE / "admissibility-cube-decision.json").read_text())
    result = cube(decision["seed"])
    for key in ("seed", "one_positions", "truth_B", "controls"):
        assert result[key] == decision[key]
    original = independent(result["seed"], 22)
    caps = cap_states()
    assert normalize(result["seed"])[0] == 0 and result["seed"] & 3 == 2
    assert all(d >= 0 and core & 16383 not in caps for d, core in original[:22])
    assert original[-1][0] == -1
    events = []
    for source in (3, 14):
        assert original[source + 1][0] - original[source][0] == 1
        before, after = result["truth_B"][source:source + 2]
        assert before == after
        consumption = [k for k in range(source) if original[k + 1][0] - original[k][0] == -1
                       and original[k + 1][0] == original[source][0]]
        start = consumption[-1] if consumption else None
        events.append({"source": source, "endpoint": source + 1,
                       "surviving_masks": [mask for mask, live in enumerate(before) if live],
                       "first_violated_strict_inequality": [sum(after), sum(before) - 1],
                       "source_state": [original[source][0], str(original[source][1])],
                       "endpoint_state": [original[source + 1][0], str(original[source + 1][1])],
                       "preceding_consumption_source": start,
                       "whole_interval_plateau": None if start is None else result["truth_B"][start] == after})
    assert events[1]["preceding_consumption_source"] == 10
    assert events[1]["whole_interval_plateau"] is False
    minimality = []
    for bit in result["one_positions"][1:]:
        row = result["seed"] ^ (1 << bit)
        states = independent(row, 4)
        delta = states[4][0] - states[3][0]
        assert delta != 1
        minimality.append({"removed_bit": bit, "seed": row, "delta_at_source3": delta})
    return {"substance": "certified finite counterexample to194 and all strict per-unit B-function ranks",
            **result, "unit_events": events, "irreducible_deletions": minimality,
            "minimality": "no nonhead one deletion retains the fixed source3 original unit",
            "original_exit_kind": "negative", "original_first_exit": 22,
            "finite_exterior_guard": 424,
            "scope": "per-unit potentials depending only on immutable q and current B_n; not excursion-only potentials"}


if __name__ == "__main__":
    result = audit()
    (HERE / "admissibility-cube-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in (
        "seed", "one_positions", "unit_events", "irreducible_deletions",
        "original_exit_kind", "original_first_exit", "finite_exterior_guard")}), flush=True)
