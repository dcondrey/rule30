"""Check exact zero ancestry and whole-row lifting for width-budget reduction."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, normalize
from g_root_width import ancestry, numbered_G_predecessor
from relay_debt import core_predecessor, debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
FIXTURES = (310, 32778, 563362, 163362, 2434186, 425506, 6628490,
            1121250, 1942037642, 4454, 33674, 2210, 19874, 140834)


def exact_parent(core: int, evidence: list[dict] | None = None) -> tuple[int, int] | None:
    candidates = []
    for layers in range(4):
        before = numbered_G_predecessor(assemble(layers, core))
        record = {"output_layers": layers, "physical_predecessor": before}
        if before is not None:
            input_layers, parent = normalize(before)
            record.update(input_layers=input_layers, normalized_input=parent)
            if input_layers == 1:
                candidates.append((parent, layers - 1))
        if evidence is not None:
            evidence.append(record)
    assert len(candidates) <= 1
    actual = core_predecessor(core)
    assert actual == (candidates[0] if candidates else None)
    return actual


def audit() -> dict:
    cases = []
    for seed in FIXTURES:
        assert seed & 3 == 2 and normalize(seed) == (0, seed)
        assert seed & 16383 not in cap_states()
        chain = [seed]
        lifted = []
        while True:
            parent = exact_parent(chain[-1])
            if parent is None or parent[1] != 0:
                break
            p = parent[0]
            child = chain[-1]
            assert p & 3 == 2 and normalize(p) == (0, p)
            assert p & 16383 not in cap_states()
            assert child.bit_length() == p.bit_length() + 4
            direct = list(numbered_rows(p, 4, DRIVE))[-1]
            assert sum(bit << j for j, bit in enumerate(direct)) == child
            assert core_step(p) == (0, child)
            observed = debt_orbit(child, 100)
            stop = next(k for k, (d, v) in enumerate(observed)
                        if d < 0 or v & 16383 in cap_states())
            horizon = min(stop, 12)
            old = debt_orbit(child, horizon)
            new = debt_orbit(p, horizon + 1)
            assert new[0] == (0, p) and new[1:] == old
            independent = []
            for time, row in enumerate(numbered_rows(assemble(2, p), 4 * (horizon + 1), DRIVE)):
                if time % 4 == 0:
                    layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
                    independent.append((layers - 2, core))
            assert independent == list(new)
            lifted.append({"child": child, "parent": p, "child_allowance": child.bit_length() // 4,
                           "parent_allowance": p.bit_length() // 4, "checked_child_steps": horizon,
                           "lifted_orbit": [list(state) for state in new]})
            chain.append(p)
        assert len(chain) - 1 <= (seed.bit_length() - 3) // 4
        cases.append({"seed": seed, "zero_ancestor_chain": chain,
                      "terminal_parent": None if parent is None else list(parent),
                      "physical_G_root": ancestry(seed)[-1], "lifted_steps": lifted})
    return {"substance": "certified finite computation; counter reduction is a separate proof",
            "cases": cases}


if __name__ == "__main__":
    report = audit()
    (HERE / "zero-parent-reduction-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps([{"seed": case["seed"], "chain": case["zero_ancestor_chain"],
                       "terminal_parent": case["terminal_parent"], "G_root": case["physical_G_root"]}
                      for case in report["cases"]]))
