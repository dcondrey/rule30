"""Confront the concrete multi-deletion survivor with the post-E laws."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from post_control_exit_budget import at_endpoint, first_exit, history
from post_exit_unit_heights import violation
from relay_height_witnesses import core_certificate
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent
ROW = 119938


def audit() -> dict:
    sigma, core = normalize(ROW)
    assert (sigma, core) == (1, 937)
    original = independent(ROW, 100)
    assert first_exit(original[:36]) is None
    at35 = at_endpoint(ROW, 35)
    assert at35["extinction_observed"]
    for control, exit_at in at35["proper_exits"]:
        assert first_exit(independent(control, exit_at)) == exit_at <= 35
    stop = first_exit(original)
    last = 100 if stop is None else stop - 1
    data = at_endpoint(ROW, last)
    assert data["extinction_observed"] and data["extinction"] == at35["extinction"]
    extinction = data["extinction"]
    sources = [k for k in range(extinction, last) if original[k + 1][0] - original[k][0] == 1]
    height = original[extinction][0]
    case = {"debt_at_extinction": height, "post_extinction_units": sources,
            "original_states": original}
    certificate = core_certificate(core)
    report = {
        "substance": "certified concrete survivor decision and finite all-buffer certificate",
        "row": ROW, "initial_sigma": sigma, "normalized_core": core,
        "observed_extinction": extinction, "debt_at_extinction": height,
        "proper_exits": data["proper_exits"],
        "post_extinction_units": sources,
        "post_extinction_heights": [original[k][0] for k in sources],
        "202_first_failure": sources[sigma + 1] + 1 if len(sources) > sigma + 1 else None,
        "207_first_failure": sources[height + 1] + 1 if len(sources) > height + 1 else None,
        "208_first_failure": violation(case),
        "first_game_exit": stop,
        "exit_kind": None if stop is None else ("negative" if original[stop][0] < 0 else "X"),
        "original_states_through_exit_or100": [[debt, str(row)] for debt, row in original[:last + 2]],
        "core_certificate": certificate,
    }
    (HERE / "surviving-proper-height-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("proper_exits", "original_states_through_exit_or100", "core_certificate")}), flush=True)
    c = result["core_certificate"]
    print(json.dumps({"core": c["core"], "capture": c["capture"], "certified": c["certified"],
                      "bad_cuts": len(c.get("bad_cuts", [])), "uncovered": c.get("uncovered_cuts", [])}), flush=True)
