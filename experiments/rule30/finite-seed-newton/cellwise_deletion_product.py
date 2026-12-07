"""Check the registered obstruction to uniform products of deletion worlds."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


HERE = Path(__file__).resolve().parent
SHIELD = 23


def closure(initial: set[int]) -> set[int]:
    shapes = set(initial)
    while True:
        expanded = shapes | {a ^ (b | c) for a in shapes for b in shapes for c in shapes}
        if expanded == shapes:
            return shapes
        shapes = expanded


def audit() -> dict:
    saved = json.loads((HERE / "head-one-neighbor-verification.json").read_text())
    assert saved["minimized_seed"] == 33674 and saved["first_failed_unit_source"] == 21
    assert saved["removed_during_minimization"] == []
    seeds = (33674, 33672, 33666)
    histories = [independent(seed, 22) for seed in seeds]
    assert all(d >= 0 and c & 16383 not in cap_states() for d, c in histories[0])
    indicators = [int(h[-1][0] - h[-2][0] == 1) for h in histories]
    assert indicators == [1, 1, 0]
    original = independent(seeds[0], 24)
    assert all(d >= 0 and c & 16383 not in cap_states() for d, c in original[:-1])
    assert original[-1][1] & 16383 in cap_states()
    stop = audit_witness(stopping_witness(seeds[0], 24))
    assert stop["stop_kind"] == "cap" and stop["stop"] == 24 and stop["initial_guard"] == 117
    worlds = []
    for seed in seeds:
        sigma, core = normalize(seed)
        worlds.append(list(numbered_rows(assemble(SHIELD + sigma, core), 1, DRIVE)))
    rows = []
    for time in (0, 1):
        width = max(len(world[time]) for world in worlds)
        rows.append([sum((world[time][cell] if cell < len(world[time]) else 0) << (2 - index)
                         for index, world in enumerate(worlds)) for cell in range(width)])
    allowed = {0, 5, 6, 7}
    assert set(rows[0]) == allowed
    violations = [j for j, triple in enumerate(rows[1]) if triple not in allowed]
    assert violations[0] == 7 * SHIELD + 2 == 163
    assert rows[0][162:165] == [5, 0, 6]
    assert rows[1][163] == 3
    assert closure(allowed) == set(range(8))
    return {"substance": "certified finite witness; all-m product obstruction proved algebraically",
            "seeds": list(seeds), "initial_sigmas": [normalize(q)[0] for q in seeds],
            "source21_unit_indicators": indicators, "shared_extra_relays": SHIELD,
            "initial_shapes": sorted(allowed), "first_violated_microstep": 1,
            "first_violated_cell": 163, "relative_cell": 2,
            "input_shapes": [5, 0, 6], "output_shape": 3,
            "or_relation_violations_before": 0, "or_relation_violations_after": len(violations),
            "full_product_closure": sorted(closure(allowed)),
            "display_cells": list(range(160, 167)),
            "initial_display": [format(x, "03b") for x in rows[0][160:167]],
            "first_microstep_display": [format(x, "03b") for x in rows[1][160:167]],
            "original_stop": stop,
            "reused_minimality": saved["minimality"],
            "scope": "uniform cellwise independent-neighbor products, all finite numbers of deletion probes"}


if __name__ == "__main__":
    result = audit()
    (HERE / "cellwise-deletion-product-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)
