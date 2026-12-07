"""Decide all unit prehistories of the registered eight-cell terminal shapes."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_parent_reduction import exact_parent
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
FIXTURES = (4454, 138, 2210, 19874, 140834, 163362, 9626, 26010, 130954, 33674)


def replay_unit_chain(source: int, steps: int, terminal: int) -> list[list[int]]:
    observed = debt_orbit(source, steps)
    assert observed[-1] == (steps, terminal)
    assert all(d == k and v & 16383 not in cap_states()
               for k, (d, v) in enumerate(observed))
    independent = []
    for time, row in enumerate(numbered_rows(assemble(2, source), 4 * steps, DRIVE)):
        if time % 4 == 0:
            layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
            independent.append((layers - 2, core))
    assert independent == list(observed)
    return [list(state) for state in observed]


def audit() -> dict:
    cases = []
    counters = []
    for terminal in range(256):
        if terminal & 127 == 2 or terminal & 16383 in cap_states():
            continue
        width = terminal.bit_length()
        chain = [{"core": terminal, "units": 0, "width": width, "credit": width}]
        ending = None
        core = terminal
        for depth in range(1, width + 2):
            evidence = []
            parent = exact_parent(core, evidence)
            if parent is None or parent[1] != 1:
                ending = {"kind": "parent_stop", "depth": depth,
                          "parent": None if parent is None else list(parent),
                          "inverse_cases": evidence}
                break
            source, change = parent
            assert source & 3 == 2 and normalize(source) == (0, source)
            assert core_step(source) == (change, core)
            assert source.bit_length() == width + 3 * depth
            observed = replay_unit_chain(source, depth, terminal)
            chain.append({"core": source, "units": depth, "width": source.bit_length(),
                          "credit": width - depth, "inverse_cases": evidence,
                          "orbit": observed})
            core = source
            if width - depth < 0:
                ending = {"kind": "unit_budget_counterexample", "depth": depth,
                          "seed": source, "orbit": observed}
                counters.append(ending)
                break
        assert ending is not None
        if terminal == 0:
            assert len(chain) == 1 and (ending["parent"] is None or ending["parent"][1] != 1)
        cases.append({"terminal": terminal, "registered_inverse_limit": width + 1,
                      "chain": chain, "ending": ending})

    by_terminal = {case["terminal"]: case for case in cases}
    switches = []
    for seed in FIXTURES:
        observed = debt_orbit(seed, 100)
        stop = next(k for k, (d, v) in enumerate(observed)
                    if d < 0 or v & 16383 in cap_states())
        blocks = []
        start = None
        for end in range(1, stop + 1):
            unit = end < stop and observed[end][0] - observed[end - 1][0] == 1
            if unit and start is None:
                start = end - 1
            if not unit and start is not None:
                last = end - 1
                terminal = observed[last][1]
                in_class = terminal.bit_length() <= 8
                block = {"start": start, "end": last, "terminal": terminal,
                         "terminal_width": terminal.bit_length(), "in_shape_class": in_class}
                if in_class:
                    chain = by_terminal[terminal]["chain"]
                    assert last - start < len(chain)
                    assert chain[last - start]["core"] == observed[start][1]
                blocks.append(block)
                start = None
        switches.append({"seed": seed, "first_game_exit": stop, "unit_blocks": blocks})
    assert any(point["core"] == 138 for point in by_terminal[16]["chain"])
    least = min(counters, key=lambda item: item["seed"]) if counters else None
    return {"substance": "certified finite computation", "terminal_width_bound": 8,
            "shape_count": len(cases), "maximum_unit_prehistory": max(len(c["chain"]) - 1 for c in cases),
            "counterexample": least, "cases": cases, "switches": switches}


if __name__ == "__main__":
    report = audit()
    (HERE / "small-unit-bursts-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("shape_count", "maximum_unit_prehistory", "counterexample")}))
    print(json.dumps([{"terminal": c["terminal"], "chain": [p["core"] for p in c["chain"]]}
                      for c in report["cases"] if len(c["chain"]) >= 3]))
