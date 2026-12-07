"""Check the two registered counterfactual shapes for early relay witnesses."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from unit_deletion_signature import independent


HERE = Path(__file__).resolve().parent


def audit() -> dict:
    tail = 130954
    relay = assemble(10, tail)
    result = []
    for name, seed in (("H", 128 * relay), ("B", relay + 1)):
        assert normalize(seed) == (0, seed)
        states = independent(seed, 3)
        changes = [states[k + 1][0] - states[k][0] for k in range(3)]
        result.append({"shape": name, "seed": str(seed), "changes": changes,
                       "unit_read_guard": max(18 + 7 * debt + 4 * k
                                              for k, (debt, _) in enumerate(states[:3])),
                       "states": [[debt, str(core)] for debt, core in states]})
    return {"substance": "certified finite computation; shape implications proved separately",
            "reference_tail": tail, "reference_layers": 10, "cases": result}


if __name__ == "__main__":
    report = audit()
    (HERE / "early-relay-witnesses-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report), flush=True)
