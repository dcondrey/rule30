"""Check the registered sixty-cell repeated-refill constructor and its stop guard."""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path

from defect_rank import normalize
from highest_bit_capacity import history
from support_stop_cylinders import physical_history
from zero_suffix import stopping_witness


HERE = Path(__file__).resolve().parent
BASE = 358
FIRST_BIT = 12
SPACING = 60


def audit() -> dict:
    parent = BASE + (1 << FIRST_BIT)
    child = parent + (1 << (FIRST_BIT + SPACING))
    before, after = history(parent), history(child)
    witness = stopping_witness(child, 100)
    assert parent == 4454 and child == 4722366482869645218150
    assert before["sigma"] == after["sigma"] == 0
    assert parent & 3 == child & 3 == 2
    assert parent & 127 != 2 and child & 127 != 2
    assert parent.bit_count() == 6 and child.bit_count() == 7
    assert witness.kind == "cap" and witness.block == after["first_game_exit"] == 23
    assert min(debt for debt, _ in after["states"]) == 0
    for record in (before, after):
        rows = physical_history(record["raw_row"], witness.block)
        assert tuple(normalize(row) for row in rows) == tuple(
            tuple(state) for state in record["states"])
        assert rows[-1].bit_length() == record["raw_row"].bit_length() + 4 * witness.block
    bound = witness.cone_width
    next_bit = FIRST_BIT + 2 * SPACING
    assert bound == 106 and next_bit == 132 and next_bit >= bound
    cap_guard = max(14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(after["states"]))
    differences = [k for k, ((d0, c0), (d1, c1)) in enumerate(zip(before["states"], after["states"]))
                   if (d0, c0 & 16383) != (d1, c1 & 16383)]
    forced = (child & ((1 << bound) - 1)).bit_count()
    return {"substance": "certified finite computation; whole-family guard implication proved in RESULTS.md",
            "family": {"base": BASE, "first_added_bit": FIRST_BIT, "spacing": SPACING},
            "parent": parent, "child": child, "parent_units": before["admissible_units"],
            "child_units": after["admissible_units"],
            "actual_unit_increment": after["admissible_units"] - before["admissible_units"],
            "required_unit_increment": 2,
            "failed_inequality": [after["admissible_units"], before["admissible_units"] + 2],
            "first_deciding_endpoint": after["first_game_exit"],
            "physical_stop": asdict(witness), "initial_guard": bound,
            "first_future_added_bit": next_bit, "first_future_added_cell": next_bit + 1,
            "maximum_earlier_cap_guard": cap_guard,
            "profile_difference_indices": differences,
            "complete_child_width_at_exit": child.bit_length() + 4 * witness.block,
            "forced_initial_ones": forced, "parent_history": before, "child_history": after}


if __name__ == "__main__":
    report = audit()
    (HERE / "sixty-spaced-refill-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("parent_history", "child_history")}), flush=True)
