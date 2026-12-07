"""Check the registered two-addition witness to deletion-neighbor replenishment."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from zero_suffix import cap_states, stopping_witness


HERE = Path(__file__).resolve().parent
BASE = 74890
REMOVED = 11
CREATED = 12


def indicator(seed: int) -> int:
    states = independent(seed, 1)
    return int(states[1][0] - states[0][0] == 1)


def neighbors(seed: int) -> list[int]:
    assert indicator(seed) == 1
    return [bit for bit in range(seed.bit_length())
            if seed >> bit & 1 and indicator(seed ^ (1 << bit)) == 0]


def audit() -> dict:
    original = BASE + (1 << REMOVED) + (1 << CREATED)
    peeled = original ^ (1 << REMOVED)
    worlds = (original, peeled, original ^ (1 << CREATED), BASE)
    states = [independent(seed, 1) for seed in worlds]
    assert [normalize(seed)[0] for seed in worlds] == [0] * 4
    assert [indicator(seed) for seed in worlds] == [1, 1, 1, 0]
    assert [after[1][0] - after[0][0] for after in states] == [1, 1, 1, 2]
    assert all(seed & 3 == 2 for seed in worlds)
    assert all(debt >= 0 and core & 16383 not in cap_states()
               for after in states[:3] for debt, core in after)
    before, after = neighbors(original), neighbors(peeled)
    assert REMOVED not in before and CREATED not in before and CREATED in after
    histories = []
    for seed in (original, peeled):
        report = analyze(seed, 100)
        end = report["first_game_exit"]
        assert end is not None
        full_states = independent(seed, end)
        witness = stopping_witness(seed, 100)
        stop = audit_witness(witness)
        assert end == witness.block + int(witness.kind == "rise")
        histories.append({"seed": seed, "first_game_exit": end,
                          "physical_stop": stop, "unit_sources": report["unit_source_indices"],
                          "debt_record": [debt for debt, _ in full_states]})
    return {"substance": "certified finite computation; cylinder and increment theorem proved separately",
            "base": BASE, "original": original, "peeled": peeled,
            "removed_bit": REMOVED, "created_neighbor_bit": CREATED,
            "unit_table": [indicator(seed) for seed in worlds],
            "world_states": [[[d, str(c)] for d, c in after] for after in states],
            "neighbors_before": before, "neighbors_after": after,
            "new_neighbors": sorted(set(after) - set(before)),
            "lost_neighbors": sorted(set(before) - set(after)),
            "edge_increment_at_created_bit": 1,
            "neighbor_count_increment": len(after) - len(before),
            "initial_ones_before": original.bit_count(),
            "initial_ones_after": peeled.bit_count(),
            "common_initial_guard": max(25, *[history["physical_stop"]["initial_guard"]
                                               for history in histories]),
            "histories": histories}


if __name__ == "__main__":
    result = audit()
    (HERE / "deletion-neighbor-refill-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)
