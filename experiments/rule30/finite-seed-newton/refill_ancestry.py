"""Complete predecessor cones of the two registered refill cylinders."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, core_step, inverse_prefix, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
CYLINDERS = ((922, 70, 14), (18918, 57, 8))


def verify() -> dict:
    reports = []
    for residue, width, exit_block in CYLINDERS:
        cases = []
        incoming = []
        for change in (-1, 0, 1, 2):
            layers = change + 1
            target = assemble(layers, residue)
            output_width = width + 7 * layers
            sources = inverse_prefix(target, output_width)
            assert sources == inverse_prefix(target, output_width, independent=True)
            eligible = []
            for source in sources:
                input_layers, parent = normalize(source)
                if input_layers != 1:
                    continue
                actual_change, child = core_step(parent)
                assert actual_change == change
                assert child & ((1 << width) - 1) == residue
                row = list(numbered_rows(source, 4, DRIVE))[-1]
                packed = sum(bit << i for i, bit in enumerate(row))
                assert normalize(packed) == (layers, child)
                eligible.append(parent)
                if change <= 0:
                    incoming.append((parent, change, child))
            cases.append({"delta": change, "output_width": output_width,
                          "input_width": output_width + 4,
                          "all_inverse_cones": list(sources),
                          "eligible_parent_cores": sorted(eligible)})
        report = {"residue": residue, "modulus_bits": width,
                  "incoming_cases": cases,
                  "all_predecessors_positive": not incoming}
        if incoming:
            parent, change, child = min(incoming)
            initial_debt = -change
            orbit = debt_orbit(parent, exit_block + 1)
            shifted = [(initial_debt + d, v) for d, v in orbit]
            report["least_nonpositive_parent"] = {
                "parent": parent, "delta": change, "child": child,
                "initial_debt": initial_debt, "orbit": shifted,
                "first_x": next((k for k, (_, v) in enumerate(shifted)
                                  if v & 16383 in cap_states()), None),
                "first_negative": next((k for k, (d, _) in enumerate(shifted)
                                         if d < 0), None)}
        reports.append(report)
    return {"substance": "certified finite computation", "cylinders": reports}


if __name__ == "__main__":
    result = verify()
    (HERE / "refill-ancestry-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps([{"residue": r["residue"],
                       "eligible_counts": [len(c["eligible_parent_cores"]) for c in r["incoming_cases"]],
                       "all_predecessors_positive": r["all_predecessors_positive"],
                       "witness": r.get("least_nonpositive_parent")}
                      for r in result["cylinders"]]))
