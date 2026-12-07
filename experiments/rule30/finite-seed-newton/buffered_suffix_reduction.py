"""Check complete finite suffixes while retaining the least needed buffer."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from raw_parent_reduction import numbered_raw_orbit, raw_orbit
from raw_unit_budget import FIXTURES
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
ROWS = FIXTURES + (34, 2050, 19874, 66434, 570114, 1121250, 336507429606)


def audit() -> dict:
    cases = []
    for row in ROWS:
        assert row & 3 == 2
        observed = raw_orbit(row, 100)
        stop = next((k for k, (debt, core) in enumerate(observed)
                     if debt < 0 or core & 16383 in cap_states()), None)
        verified = stop if stop is not None else 100
        last = stop - 1 if stop is not None else 100
        assert numbered_raw_orbit(row, verified) == observed[:verified + 1]
        counts = [0]
        for k in range(1, last + 1):
            counts.append(counts[-1] + (observed[k][0] - observed[k - 1][0] == 1))
        width = row.bit_length()
        allowance = width // 4
        accepted = []
        rejected = []
        for end in range(2, last + 1):
            for start in range(1, end):
                debt, core = observed[start]
                floor_debt = min(d for d, _ in observed[start:end + 1])
                buffer = debt - floor_debt
                child = assemble(buffer, core)
                assert child & 3 == 2 and normalize(child) == (buffer, core)
                child_width = child.bit_length()
                assert child_width == width + 4 * start - 7 * floor_debt
                spent = counts[start]
                child_allowance = child_width // 4
                passes_charge = spent + child_allowance <= allowance
                drop = width - child_width
                assert passes_charge == (drop >= 4 * spent + width % 4 - 3)
                record = {"start": start, "endpoint": end, "floor_debt": floor_debt,
                          "actual_debt_at_cut": debt, "retained_buffer": buffer,
                          "child_raw_row": child, "child_core": core,
                          "child_width": child_width, "width_drop": drop,
                          "spent_units": spent, "child_allowance": child_allowance,
                          "original_allowance": allowance}
                if child_width >= width:
                    record["first_failed_condition"] = "strict_width_descent"
                    rejected.append(record)
                    continue
                if not passes_charge:
                    record["first_failed_condition"] = "spent_units_plus_allowance"
                    rejected.append(record)
                    continue
                suffix = raw_orbit(child, end - start)
                assert suffix == tuple((d - floor_debt, v) for d, v in observed[start:end + 1])
                assert all(d >= 0 and v & 16383 not in cap_states() for d, v in suffix)
                assert numbered_raw_orbit(child, end - start) == suffix
                child_units = sum(suffix[k + 1][0] - suffix[k][0] == 1
                                  for k in range(len(suffix) - 1))
                assert child_units == counts[end] - spent
                assert allowance + 1 - spent > child_allowance
                if counts[end] > allowance:
                    assert child_units > child_allowance
                record.update(original_units=counts[end], child_units=child_units,
                              shifted_endpoint=end - start)
                accepted.append(record)
        sigma, core = normalize(row)
        cases.append({"raw_row": row, "sigma": sigma, "core": core,
                      "first_game_exit": stop, "checked_last_endpoint": last,
                      "accepted": accepted, "rejected": rejected})
    return {"substance": "certified finite computation; universal cut law is a separate proof",
            "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "buffered-suffix-reduction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps([{"raw_row": case["raw_row"], "accepted": len(case["accepted"]),
                       "buffered": sum(cut["retained_buffer"] > 0 for cut in case["accepted"])}
                      for case in report["cases"]]))
