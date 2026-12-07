"""Check the actual-debt identities used by the critical-buffer reduction."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import at_endpoint
from relay_height_witnesses import lift
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    proper, cut, extra = 130, 6, 2
    shifted = lift(proper, extra)
    original = lift(33674, extra)
    before = independent(proper, cut)
    after = independent(shifted, cut)
    assert after == tuple((debt + extra, core) for debt, core in before)
    assert shifted != original and shifted & original == shifted
    virtual = independent(1, 34)
    buffer = max(0, -min(debt for debt, _ in virtual))
    critical = at_endpoint(lift(1, buffer), 34)
    larger = at_endpoint(lift(1, 5), 34)
    assert critical["extinction_observed"] and larger["extinction_observed"]
    assert critical["extinction"] <= larger["extinction"]
    report = {"substance": "certified finite identities; general reduction proved in RESULTS.md158",
              "proper_raw_row": proper, "proper_initial_sigma": normalize(proper)[0],
              "lifted_proper_raw_row": str(shifted), "lifted_initial_sigma": normalize(shifted)[0],
              "debt_shift": extra, "cut": cut,
              "core1_endpoint": 34, "minimum_admissible_buffer": buffer,
              "critical_extinction": critical["extinction"],
              "buffer5_extinction": larger["extinction"]}
    (HERE / "critical-buffer-height-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    print(json.dumps(audit()), flush=True)
