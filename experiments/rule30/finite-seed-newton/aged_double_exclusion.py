"""Certify the four-block physical prehistory exclusion for every double."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import inverse_prefix
from first_double_guard import SELECTORS


HERE = Path(__file__).resolve().parent


def verify(saved: dict | None = None) -> dict:
    targets = sorted(SELECTORS)
    width = 18
    levels = []
    for depth in range(1, 5):
        parents = []
        for target in targets:
            cones = inverse_prefix(target, width)
            assert cones == inverse_prefix(target, width, independent=True)
            parents.extend(cones)
        assert len(parents) == len(set(parents))
        level = {"physical_blocks": depth, "input_cells": width + 4,
                 "parents": sorted(parents)}
        levels.append(level)
        targets = level["parents"]
        width += 4
    assert not targets
    report = {"substance": "certified finite computation", "source_selectors": sorted(SELECTORS),
              "levels": levels, "first_empty_depth": next(i + 1 for i, level in enumerate(levels)
                                                          if not level["parents"])}
    if saved is not None:
        assert report == saved
    return report


if __name__ == "__main__":
    report = verify()
    (HERE / "aged-double-exclusion-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"first_empty_depth": report["first_empty_depth"],
                      "parent_counts": [len(level["parents"]) for level in report["levels"]]}))
