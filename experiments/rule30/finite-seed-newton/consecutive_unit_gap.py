"""Check the debt-independent bound on a nondecreasing unit pair."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from post_control_exit_budget import FIXTURES, first_exit
from surplus_ancestry import ROWS
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent
GAP_BOUND = 18214697


def audit() -> dict:
    pairs = []
    for row in sorted(set(ROWS + FIXTURES + (assemble(3, 9),))):
        states = independent(row, 100)
        stopped = first_exit(states)
        last = 100 if stopped is None else stopped - 1
        units = [k for k in range(max(0, last)) if states[k + 1][0] - states[k][0] == 1]
        for k, l in zip(units, units[1:]):
            baseline = states[k][0]
            changes = [states[j + 1][0] - states[j][0] for j in range(k + 1, l)]
            assert 1 not in changes
            doubles, consumptions = changes.count(2), changes.count(-1)
            gain = states[l][0] - baseline
            assert gain == 1 + 2 * doubles - consumptions
            assert doubles <= 139
            crossed = next((j for j in range(k + 1, l + 1) if states[j][0] < baseline), None)
            if crossed is not None:
                assert gain < 0
                assert all(states[j + 1][0] - states[j][0] <= 0 for j in range(crossed, l))
            if gain >= 0:
                assert crossed is None and l - k <= GAP_BOUND and gain <= 279
                restarted = assemble(1, states[k + 1][1])
                shifted = independent(restarted, l - k - 1)
                assert shifted == tuple((debt - baseline, core) for debt, core in states[k + 1:l + 1])
                assert first_exit(shifted) is None
            pairs.append({"row": str(row), "initial_sigma": normalize(row)[0],
                          "sources": [k, l], "heights": [baseline, states[l][0]],
                          "gain": gain, "gap": l - k, "doubles": doubles,
                          "consumptions": consumptions, "first_below_baseline": crossed})
    report = {"substance": "certified finite checks; universal proof in RESULTS.md165",
              "gap_bound": GAP_BOUND, "pairs": pairs,
              "core9_pairs": [pair for pair in pairs if int(pair["row"]) == assemble(3, 9)],
              "4454_pairs": [pair for pair in pairs if int(pair["row"]) == 4454]}
    (HERE / "consecutive-unit-gap-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    result = audit()
    print(json.dumps({key: value for key, value in result.items() if key != "pairs"}), flush=True)
