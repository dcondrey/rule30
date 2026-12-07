from __future__ import annotations

import hashlib
import json
import os
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from coupled_birth_rank import cones, exact_feasible, full_control
from coupled_image_rank import image_domain, validate
from coupled_universal_rank import exact_certificate, recover_dual
from signed_coupled_rank import make_model, recover

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def save(path, data):
    temporary = path.with_name(path.name+f".{os.getpid()}.pending")
    temporary.write_text(json.dumps(data, indent=2)+"\n")
    temporary.replace(path)


def solve(model, iteration):
    saved_path = HERE/"signed_refinement.json"
    if saved_path.exists():
        saved = json.loads(saved_path.read_text())
        if saved.get("status") == "exact_infeasible" and saved.get("model_sha256") == model.digest():
            support = [(x["row"], Fraction(x["weight"])) for x in saved["witness"]]
            assert str(exact_certificate(model, support)) == saved["bound"]
            return {"status": "exact_infeasible", "bound": saved["bound"], "witness": saved["witness"]}
    A, b = model.sparse(), np.array(model.rhs, dtype=float)
    objective = np.array([float(k[0] == "norm") for k in model.variables])
    opts = {"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9}
    primal = linprog(objective, A_ub=A, b_ub=b, bounds=[(None, None)]*len(objective),
                     method="highs", options=opts)
    attempt = {"model_sha256": model.digest(), "status": primal.status, "message": primal.message}
    if primal.success:
        attempt["floating_values"] = [repr(float(x)) for x in primal.x]
        save(HERE/f"signed_refinement_numeric_{iteration}.json", attempt)
        values = [Fraction(float(x)).limit_denominator(10**8) for x in primal.x]
        try:
            exact_feasible(model, values)
        except AssertionError:
            values = recover(model, primal.x)
        exact_feasible(model, values)
        return {"status": "exact_feasible", "values": values}
    assert primal.status == 2, "optimizer did not resolve this rank class"
    eq = vstack([A.transpose(), csr_matrix(b.reshape(1, -1))], format="csr")
    target = np.zeros(len(objective)+1)
    target[-1] = -1
    dual = linprog(np.ones(len(model.rows)), A_eq=eq, b_eq=target, bounds=(0, None),
                   method="highs", options=opts)
    attempt.update(dual_status=dual.status, dual_message=dual.message)
    assert dual.success
    selected = [i for i, x in enumerate(dual.x) if x > 1e-10]
    floats = [dual.x[i] for i in selected]
    attempt["dual_support"] = [[i, repr(float(x)), model.labels[i]] for i, x in zip(selected, floats)]
    save(HERE/f"signed_refinement_numeric_{iteration}.json", attempt)
    support = [(i, Fraction(float(x)).limit_denominator(10**8)) for i, x in zip(selected, floats)]
    try:
        bound = exact_certificate(model, support)
    except AssertionError:
        support = recover_dual(model, selected, floats)
        bound = exact_certificate(model, support)
    return {"status": "exact_infeasible", "bound": str(bound),
            "witness": [{"row": i, "weight": str(x), "label": model.labels[i]} for i, x in support]}


def add_counter(words, cycles, history, counter, rank_values, control):
    assert counter["word"] not in [c["word"] for c in words]
    words.append({k: counter[k] for k in ("word", "following", "branches")})
    if counter["live_cycle"] is not None:
        cycles.append(counter["live_cycle"])
    history.append({**counter, "candidate_rank_values": [str(x) for x in rank_values],
                    "complete_coupled_control": control})


def main():
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    path = HERE/"signed_refinement_state.json"
    if path.exists():
        checkpoint = json.loads(path.read_text())
        words, cycles, history = checkpoint["basis"], checkpoint["live_cycles"], checkpoint["refinements"]
        assert make_model(words, cycles, stable, pred, edges)[0].digest() == checkpoint["model_sha256"]
    else:
        seed = json.loads((HERE/"signed_coupled_rank.json").read_text())
        words, cycles, history = seed["basis"], seed["live_cycles"], []
        add_counter(words, cycles, history, seed["counterexample"], seed["rank_values"],
                    seed["complete_coupled_controls"][0])
    while True:
        model, lower_graphs = make_model(words, cycles, stable, pred, edges)
        checkpoint = {"basis": words, "live_cycles": cycles, "refinements": history,
                      "model_sha256": model.digest()}
        save(path, checkpoint)
        print(json.dumps({"refinement": len(history), "variables": len(model.variables),
                          "inequalities": len(model.rows), "words": len(words), "cycles": len(cycles)}), flush=True)
        answer = solve(model, len(history))
        if answer["status"] == "exact_infeasible":
            certs, counter = [], None
            break
        values, certs, counter = answer["values"], [], None
        for (s, p), r in sorted(edges.items()):
            for f in sorted(pred[s]):
                cert, word = validate(model, values, f, s, p, r)
                if word is not None:
                    counter = cert
                    break
                certs.append(cert)
            if counter is not None:
                break
        if counter is None:
            break
        print(json.dumps({"f": counter["f"], "edge": [counter["s"], counter["p"]],
                          "counter_length": len(counter["word"]), "gain": counter["difference"],
                          "bound": counter["bound"]}), flush=True)
        control = full_control(counter, counter["s"], counter["r"])
        add_counter(words, cycles, history, counter, values[:49*len(stable)], control)
    data = {"status": answer["status"], "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "basis": words, "live_cycles": cycles, "refinements": history,
            "variables": len(model.variables), "inequalities": len(model.rows), "model_sha256": model.digest(),
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "all_word_rank_proved": False, "prefix_edges_are_one_orbit": False}
    if answer["status"] == "exact_infeasible":
        data.update(bound=answer["bound"], witness=answer["witness"])
        controls = {(x["label"][1], x["label"][3], x["label"][5]) for x in answer["witness"]
                    if x["label"][0] == "transition"}
        data["complete_coupled_controls"] = [full_control(words[i], s, r) for i,s,r in sorted(controls)]
    else:
        data.update(rank_values=[str(x) for x in values[:49*len(stable)]],
                    lower_certificates=[{"s": s, "potential": [[list(t), str(values[model.indices["lower", s, t]])]
                      for t in sorted(lower_graphs[s & 1]["live"])]} for s in sorted(stable)],
                    descent_certificates=certs, producer_all_word_descent=True)
    sources = (Path(__file__), HERE/"signed_coupled_rank.py", HERE/"coupled_image_rank.py",
               HERE/"coupled_birth_rank.py", HERE/"coupled_universal_rank.py", HERE/"left_rank.py", HERE/"PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE/"signed_refinement.json", data)
    print(json.dumps({"status": data["status"], "refinements": len(history), "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
