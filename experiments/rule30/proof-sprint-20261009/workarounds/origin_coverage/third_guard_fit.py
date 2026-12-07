from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from coupled_birth_rank import cones, features, rank_value
from coupled_image_rank import image_domain, necessary_model
from finite_bridge import block
from first_image_rank import graph, solve, path
from front_rank_refinement import validate
from front_word_rank import recognizer, front_graph
from left_rank import dual, PREFIXES
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard import evaluate
from third_guard_rank import augment, compact

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def guarded(word):
    current, branches, following = tuple(word), [], None
    for i in range(3):
        answer = dual(current)
        if answer is None:
            return None
        branch, current = answer
        branches.append(branch)
        if i == 0:
            following = current
    return {"word": list(word), "following": list(following),
            "branches": branches[:2], "third_branch": branches[2]}


def model_for(words, cycles, stable, pred, controls):
    model = necessary_model([], stable, pred, controls, cycles)
    for i, c in enumerate(words):
        u, v = tuple(c["word"]), tuple(c["following"])
        assert guarded(u) == c
        f, (d, e), g = PREFIXES.index(u[:4]), c["branches"], c["third_branch"]
        before, after = features(u, d), features(v, e)
        for (s, p), r in sorted(controls.items()):
            if f not in pred[s] or (s & 1, p & 1, block(p & 31) & 1) != (d, e, g):
                continue
            terms = [(("offset", p), 1), (("offset", s), -1)]
            terms += [(("weight", p, q, a), n) for (q, a), n in after.items()]
            terms += [(("weight", s, q, a), -n) for (q, a), n in before.items()]
            model.row(terms, -int(d == 0 and e == 1), ("transition", i, f, s, p, r))
    return model


def validate_case(model, values, g, f, s, p, r):
    zero = all(values[model.indices["weight", c, q, a]] == 0
               for c in (s, p) for q in range(16) for a in range(3))
    if not zero or g["empty"]:
        return validate(model, values, g, f, s, p, r)
    difference = values[model.indices["offset", p]] - values[model.indices["offset", s]]
    bound = -int(s & 1 == 0 and p & 1 == 1)
    if difference <= bound:
        return {"f": f, "s": s, "p": p, "r": r, "empty": False,
                "maximum": str(difference), "potential_default": str(difference),
                "potential_exceptions": []}, None
    word = PREFIXES[f] + path(g, g["start"])
    answer = dual(word)
    assert answer is not None and answer[0] == s & 1
    assert rank_value(model, values, p, answer[1]) - rank_value(model, values, s, word) == difference
    return {"f": f, "s": s, "p": p, "r": r, "word": list(word), "following": list(answer[1]),
            "branches": [s & 1, p & 1], "difference": str(difference), "bound": bound,
            "live_cycle": None}, word


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--residue", type=int, choices=range(4), required=True)
    residue = parser.parse_args().residue
    cone_rows = cones()
    stable, pred, controls = image_domain(cone_rows)
    state_path = HERE / f"third_guard_fit_state_{residue}.json"
    if state_path.exists():
        state = json.loads(state_path.read_text())
        words, cycles, history, rejected = [state[k] for k in ("basis", "live_cycles", "refinements", "old_basis_without_third_guard")]
    else:
        old = json.loads((HERE / f"front_rank_state_{residue}.json").read_text())["basis"]
        words, rejected = [], []
        for c in old:
            new = guarded(c["word"])
            if new is None:
                rejected.append(c)
            else:
                words.append(new)
        source = json.loads((HERE / "third_guard_rank.json").read_text())
        for component in source["results"]:
            if component["residue"] == residue:
                for trial in component["trials"]:
                    c = guarded(trial["counterexample"]["word"])
                    assert c is not None
                    if c["word"] not in [w["word"] for w in words]:
                        words.append(c)
        cycles, history = [], []
    D, M, bases, graphs = recognizer(residue), reverse_machine(), {}, {}
    while True:
        model = model_for(words, cycles, stable, pred, controls)
        save(state_path, {"residue": residue, "basis": words, "live_cycles": cycles, "refinements": history,
                          "old_basis_without_third_guard": rejected, "model_sha256": model.digest()})
        print(json.dumps({"residue": residue, "words": len(words), "cycles": len(cycles), "variables": len(model.variables), "inequalities": len(model.rows)}), flush=True)
        answer = solve(model, HERE / f"third_guard_fit_numeric_{residue}_{len(history)}.json")
        certs, counter, control = [], None, None
        if answer["status"] == "exact_infeasible":
            break
        for (s, p), r in sorted(controls.items()):
            for f in sorted(pred[s]):
                case = (f, s & 1, p & 1, block(p & 31) & 1)
                if case not in graphs:
                    prefix = case[:3]
                    if prefix not in bases:
                        bases[prefix] = front_graph(graph(*prefix, M), D, f)
                    graphs[case] = augment(bases[prefix], *case)
                    print(json.dumps({"residue": residue, "new_graph": case, "live": len(graphs[case]["live"])}), flush=True)
                cert, word = validate_case(model, answer["values"], graphs[case], f, s, p, r)
                if word is not None:
                    counter = cert
                    control = evaluate(list(word), s + 128 * r)
                    assert control["third_guard_accepted"] and control["next_seven_control"] == p
                    break
                compact(cert)
                certs.append(cert)
            if counter is not None:
                break
        if counter is None:
            break
        history.append({**counter, "candidate_rank_values": [str(x) for x in answer["values"]], "complete_three_guard_control": control})
        c = guarded(counter["word"])
        assert c is not None and c["word"] not in [w["word"] for w in words]
        words.append(c)
        if counter["live_cycle"] is not None:
            cycles.append(counter["live_cycle"])
        print(json.dumps({"residue": residue, "counter": [counter[k] for k in ("f", "s", "p", "difference", "bound")]}), flush=True)
    sources = (Path(__file__), HERE / "third_guard_rank.py", HERE / "third_guard.py", HERE / "first_image_rank.py",
               HERE / "front_rank_refinement.py", HERE / "THREE_GUARD_FIT_PREREGISTRATION.md")
    data = {"residue": residue, "status": answer["status"], "basis": words, "live_cycles": cycles,
            "refinements": history, "old_basis_without_third_guard": rejected,
            "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "variables": len(model.variables), "inequalities": len(model.rows), "model_sha256": model.digest(),
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "prefix_edges_are_one_orbit": False,
            "producer_all_word_descent": answer["status"] == "exact_feasible" and counter is None,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    if answer["status"] == "exact_infeasible":
        data.update(bound=answer["bound"], witness=answer["witness"])
    else:
        data.update(rank_values=[str(v) for v in answer["values"]], descent_certificates=certs)
    save(HERE / f"third_guard_fit_result_{residue}.json", data)
    print(json.dumps({"residue": residue, "status": data["status"], "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
