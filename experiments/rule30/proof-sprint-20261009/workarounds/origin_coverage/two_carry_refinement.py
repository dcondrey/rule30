from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from coupled_birth_rank import cones
from coupled_image_rank import image_domain
from finite_bridge import block
from first_image_rank import graph, solve
from front_word_rank import recognizer, front_graph
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard import evaluate
from third_guard_fit import guarded
from third_guard_rank import augment
from two_carry_rank import build
from two_carry_validate import validate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    state_path = HERE / "two_carry_refinement_state_1.json"
    if state_path.exists():
        state = json.loads(state_path.read_text())
    else:
        point = json.loads((HERE / "two_carry_rank.json").read_text())
        tested = json.loads((HERE / "two_carry_validation.json").read_text())
        receipt = json.loads((HERE / "two_carry_verification.json").read_text())
        assert receipt["verified"] and receipt["counter_gain"] == "2"
        for name in ("two_carry_rank.json", "two_carry_validation.json"):
            assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == receipt["artifact_sha256"][name]
        counter = tested["counterexample"]
        assert counter is not None
        new = guarded(counter["word"])
        assert new is not None
        words, cycles = point["basis"] + [new], list(point["live_cycles"])
        assert len({tuple(c["word"]) for c in words}) == len(words)
        if counter["live_cycle"] is not None:
            cycles.append(counter["live_cycle"])
        history = [{**counter, "candidate_rank_values": point["values"], "complete_three_guard_control": tested["complete_three_guard_control"]}]
        state = {"residue": 1, "basis": words, "live_cycles": cycles, "refinements": history}
    cone_rows = cones()
    stable, pred, controls = image_domain(cone_rows)
    D, M, bases, graphs = recognizer(1), reverse_machine(), {}, {}
    while True:
        model = build(state, stable, pred, controls)
        state["model_sha256"] = model.digest()
        save(state_path, state)
        print(json.dumps({"words": len(state["basis"]), "cycles": len(state["live_cycles"]), "variables": len(model.variables), "inequalities": len(model.rows)}), flush=True)
        answer = solve(model, HERE / f"two_carry_refinement_numeric_{len(state['refinements'])}.json")
        certs, counter, control = [], None, None
        if answer["status"] == "exact_infeasible":
            break
        x = dict(zip(model.variables, answer["values"]))
        for (s, p), r in sorted(controls.items()):
            for f in sorted(pred[s]):
                case = (f, s & 1, p & 1, block(p & 31) & 1)
                if case not in graphs:
                    prefix = case[:3]
                    if prefix not in bases:
                        bases[prefix] = front_graph(graph(*prefix, M), D, f)
                    graphs[case] = augment(bases[prefix], *case)
                    print(json.dumps({"new_graph": case, "live": len(graphs[case]["live"])}), flush=True)
                cert, word = validate(x, graphs[case], f, s, p, r)
                if word is not None:
                    counter = cert
                    control = evaluate(list(word), s + 128 * r)
                    assert control["third_guard_accepted"] and control["next_seven_control"] == p
                    break
                certs.append(cert)
            if counter is not None:
                break
        if counter is None:
            break
        new = guarded(counter["word"])
        assert new is not None and new["word"] not in [c["word"] for c in state["basis"]]
        state["basis"].append(new)
        if counter["live_cycle"] is not None:
            state["live_cycles"].append(counter["live_cycle"])
        state["refinements"].append({**counter, "candidate_rank_values": [str(v) for v in answer["values"]], "complete_three_guard_control": control})
        print(json.dumps({"counter": [counter[k] for k in ("f", "s", "p", "difference", "bound")], "word_length": len(counter["word"])}), flush=True)
    data = {**state, "status": answer["status"], "variables": len(model.variables), "inequalities": len(model.rows),
            "right_cones": cone_rows, "stable_controls": sorted(stable), "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "producer_all_word_descent": answer["status"] == "exact_feasible" and counter is None}
    if answer["status"] == "exact_infeasible":
        data.update(bound=answer["bound"], witness=answer["witness"])
    else:
        data.update(values=[str(v) for v in answer["values"]], descent_certificates=certs,
                    uniform_lower_bound=str(min(x["offset", s] for s in stable)))
    sources = (Path(__file__), HERE / "two_carry_rank.py", HERE / "two_carry_validate.py", HERE / "TWO_CARRY_REFINEMENT_PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "two_carry_refinement_result_1.json", data)
    print(json.dumps({"status": data["status"], "words": len(state["basis"]), "cycles": len(state["live_cycles"]), "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
