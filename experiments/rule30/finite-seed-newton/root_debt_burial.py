"""Certify exact returns of finite-G root and debt across unit events."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from g_root_width import ancestry
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    cases = []
    for raw in (4454, 3814, 1154):
        sigma, initial = normalize(raw)
        orbit = [(sigma + d, core) for d, core in debt_orbit(initial, 100)]
        end = next(k for k, (d, core) in enumerate(orbit)
                   if d < 0 or core & 16383 in cap_states())
        observed = orbit[:end + 1]
        numbered = []
        for time, row in enumerate(numbered_rows(assemble(2 + sigma, initial), 4 * end, DRIVE)):
            if time % 4 == 0:
                layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
                numbered.append((layers - 2, core))
        assert numbered == observed
        if raw == 4454:
            intervals = [(0, 2), (2, 17)]
        elif raw == 3814:
            intervals = [(0, 12)]
        else:
            start = next(k for k, (d, _) in enumerate(observed) if d == 0)
            unit = next(k for k in range(start, end)
                        if observed[k + 1][0] - observed[k][0] == 1)
            finish = next(k for k in range(unit + 1, end) if observed[k][0] == 0)
            intervals = [(start, finish)]
        returns = []
        for start, finish in intervals:
            assert observed[start][0] == observed[finish][0] == 0
            assert all(d >= 0 and core & 16383 not in cap_states()
                       for d, core in observed[start:finish + 1])
            source = observed[start][1]
            assert source & 3 == 2
            physical = []
            for time, row in enumerate(numbered_rows(source, 4 * (finish - start), DRIVE)):
                if time % 4 == 0:
                    packed = sum(bit << j for j, bit in enumerate(row))
                    physical.append(packed)
                    d, core = observed[start + time // 4]
                    assert packed == assemble(d, core)
            before = ancestry(source)
            after = ancestry(observed[finish][1])
            assert after[finish - start:] == before
            assert after[-1] == before[-1]
            units = [k for k in range(start, finish)
                     if observed[k + 1][0] - observed[k][0] == 1]
            assert units
            returns.append({"indices": [start, finish], "source": source,
                            "target": observed[finish][1], "root": before[-1],
                            "ages": [len(before) - 1, len(after) - 1],
                            "endpoint_debts": [0, 0], "unit_transitions": units,
                            "physical_block_rows": physical})
        cases.append({"raw_seed": raw, "sigma": sigma, "initial_core": initial,
                      "orbit": [list(state) for state in observed], "returns": returns})
    return {"substance": "certified finite computation", "cases": cases,
            "killed_class": "F(complete finite G root,current debt) with strict unit drops and no increases"}


if __name__ == "__main__":
    report = audit()
    (HERE / "root-debt-burial.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"returns": [{"raw_seed": case["raw_seed"], "returns": case["returns"]}
                                  for case in report["cases"]]}))
