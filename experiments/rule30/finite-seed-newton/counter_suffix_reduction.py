"""Check finite suffix cuts for the universal unit-counter reduction."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from positive_child_reduction import eligible
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
FIXTURES = (138, 4454, 33674, 130954, 3814, 2210, 19874,
            140834, 163362, 9626, 26010, 1942037642, 262118,
            943137930, 242589748362)


def numbered_orbit(seed: int, blocks: int) -> tuple[tuple[int, int], ...]:
    states = []
    for time, row in enumerate(numbered_rows(assemble(2, seed), 4 * blocks, DRIVE)):
        if time % 4 == 0:
            layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
            states.append((layers - 2, core))
    return tuple(states)


def audit() -> dict:
    cases = []
    for seed in FIXTURES:
        assert seed & 3 == 2 and normalize(seed) == (0, seed)
        observed = debt_orbit(seed, 100)
        stop = next((k for k, (debt, core) in enumerate(observed)
                     if debt < 0 or core & 16383 in cap_states()), None)
        last = stop - 1 if stop is not None else 100
        verified = stop if stop is not None else 100
        assert numbered_orbit(seed, verified) == observed[:verified + 1]
        counts = [0]
        for k in range(1, last + 1):
            counts.append(counts[-1] + (observed[k][0] - observed[k - 1][0] == 1))
        width = seed.bit_length()
        allowance = width // 4
        accepted = []
        rejected = []
        returns = []
        for end in range(2, last + 1):
            for start in range(1, end):
                debt, child = observed[start]
                child_width = child.bit_length()
                record = {"endpoint": end, "start": start, "child": child,
                          "child_width": child_width, "spent_units": counts[start],
                          "child_allowance": child_width // 4}
                if any(d < debt for d, _ in observed[start:end + 1]):
                    record["first_failed_condition"] = "suffix_debt_barrier"
                    rejected.append(record)
                    continue
                if debt == 0:
                    assert child_width == width + 4 * start
                    returns.append({"endpoint": end, "start": start, "width_gain": 4 * start})
                if child_width >= width:
                    record["first_failed_condition"] = "strict_width_descent"
                    rejected.append(record)
                    continue
                if counts[start] + child_width // 4 > allowance:
                    record["first_failed_condition"] = "spent_units_plus_allowance"
                    rejected.append(record)
                    continue
                assert child & 3 == 2 and normalize(child) == (0, child)
                shifted = debt_orbit(child, end - start)
                assert shifted == tuple((d - debt, v) for d, v in observed[start:end + 1])
                assert numbered_orbit(child, end - start) == shifted
                child_units = sum(shifted[k + 1][0] - shifted[k][0] == 1
                                  for k in range(len(shifted) - 1))
                assert child_units == counts[end] - counts[start]
                assert allowance + 1 - counts[start] > child_width // 4
                first = next(k for k in range(end)
                             if observed[k + 1][0] > observed[k][0])
                first_change = observed[first + 1][0] - observed[first][0]
                old_cut = (eligible(width, first, first_change)
                           and all(d >= first_change for d, _ in observed[first + 1:end + 1]))
                record.update(original_units=counts[end], child_units=child_units,
                              shifted_endpoint=end - start, width_drop=width - child_width,
                              first_restoration_cut_applies=old_cut)
                accepted.append(record)
        cases.append({"seed": seed, "first_game_exit": stop,
                      "checked_last_endpoint": last, "accepted": accepted,
                      "rejected": rejected, "debt_zero_returns": returns})
    return {"substance": "certified finite computation; normalization is a separate proof",
            "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "counter-suffix-reduction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps([{"seed": case["seed"], "accepted_cuts": len(case["accepted"]),
                       "last_endpoint": case["checked_last_endpoint"],
                       "not_covered_by_first_restoration": [cut for cut in case["accepted"]
                                                             if not cut["first_restoration_cut_applies"]]}
                      for case in report["cases"]]))
