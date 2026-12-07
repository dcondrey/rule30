from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from coupled_birth_rank import cones
from coupled_image_rank import image_domain
from finite_bridge import block
from first_image_rank import graph
from front_word_rank import recognizer, front_graph
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard import evaluate
from third_guard_rank import augment
from two_carry_validate import validate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    points = json.loads((HERE / "carry_width.json").read_text())
    receipt = json.loads((HERE / "carry_width_verification.json").read_text())
    assert receipt["verified"]
    for name, expected in receipt["artifact_sha256"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == expected
    point = points["results"][0]
    assert point["width"] == 4 and point["status"] == "exact_feasible"
    stable, pred, controls = image_domain(cones())
    keys = []
    for s in sorted(stable):
        keys.append(("offset", s))
        keys.extend(("weight", s, q, a) for q, a in product(range(16), range(3)))
    x4 = dict(zip(keys, map(Fraction, point["values"])))
    x = {( "offset", s): x4["offset", s] for s in stable}
    x.update({("weight", s, q1, q2, a): x4["weight", s, q1, a]
              for s, q1, q2, a in product(stable, range(16), range(16), range(3))})
    cases = [(f, s, p, r) for (s, p), r in sorted(controls.items()) for f in sorted(pred[s])]
    cases.sort(key=lambda c: (c[:3] != (1, 1, 7), c))
    M, D, bases, graphs = reverse_machine(), recognizer(1), {}, {}
    certs, counter, control = [], None, None
    for f, s, p, r in cases:
        case = (f, s & 1, p & 1, block(p & 31) & 1)
        if case not in graphs:
            prefix = case[:3]
            if prefix not in bases:
                bases[prefix] = front_graph(graph(*prefix, M), D, f)
            graphs[case] = augment(bases[prefix], *case)
            print(json.dumps({"case": case, "live": len(graphs[case]["live"])}), flush=True)
        cert, word = validate(x, graphs[case], f, s, p, r)
        if word is not None:
            counter = cert
            control = evaluate(list(word), s + 128 * r)
            assert control["third_guard_accepted"] and control["next_seven_control"] == p
            break
        certs.append(cert)
        print(json.dumps({"passed_case": [f, s, p, r], "maximum": cert.get("maximum")}), flush=True)
    sources = (Path(__file__), HERE / "two_carry_validate.py", HERE / "third_guard_rank.py",
               HERE / "CARRY_WIDTH_VALIDATION_PREREGISTRATION.md")
    data = {"width": 4, "residue": 1, "counterexample": counter, "complete_three_guard_control": control,
            "descent_certificates": certs, "producer_all_word_descent": counter is None,
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            "artifact_sha256": {"carry_width.json": hashlib.sha256((HERE / "carry_width.json").read_bytes()).hexdigest()}}
    save(HERE / "carry_width_validation.json", data)
    print(json.dumps({"passed_cases": len(certs), "counter": None if counter is None else
                      {k: counter[k] for k in ("f", "s", "p", "difference", "bound")},
                      "word_length": None if counter is None else len(counter["word"])}), flush=True)


if __name__ == "__main__":
    main()
