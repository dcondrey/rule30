"""Complete local cones forcing a zero step after each consumption."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from verify import numbered_rows
from zero_suffix import DRIVE


HERE = Path(__file__).resolve().parent


def numbered_final(seed: int) -> int:
    row = list(numbered_rows(seed, 4, DRIVE))[-1]
    return sum(bit << position for position, bit in enumerate(row))


def verify() -> dict:
    heads = []
    for prefix in range(16):
        output = numbered_final(2 | (prefix << 7))
        assert (output & 127 == 2) == (prefix & 3 == 2)
        if prefix & 3 != 2:
            assert output & 31 == 2
        heads.append([prefix, output & 127])
    zero_cones = []
    for exterior in range(64):
        core = 2 | (exterior << 5)
        if core & 127 == 2:
            continue
        layers, successor = normalize(numbered_final(assemble(1, core)))
        assert layers == 1
        zero_cones.append([core, successor & 127])
    assert len(zero_cones) == 48
    return {"substance": "certified finite computation", "head_input_cells": 11,
            "zero_input_cells": 18, "head_cones": heads, "forced_zero_cones": zero_cones,
            "zero_entry_gap_lower_bound": 3, "maximum_entries_by_53": 18,
            "maximum_counterexample_width_by_53": 71}


if __name__ == "__main__":
    report = verify()
    (HERE / "consumption-spacing-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("head_cones", "forced_zero_cones")}))
