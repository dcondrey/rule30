from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from carry_width import build
from coupled_birth_rank import Model, cones
from coupled_image_rank import image_domain
from first_image_rank import graph, solve
from front_word_rank import recognizer, front_graph
from left_rank import PREFIXES, generator_action
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard_fit import guarded
from third_guard_rank import augment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    state = json.loads((HERE / "carry_width_input.json").read_text())
    tested = json.loads((HERE / "carry_width_validation.json").read_text())
    counter = tested["counterexample"]
    assert counter is not None
    word = guarded(counter["word"])
    assert word is not None and word["word"] not in [c["word"] for c in state["basis"]]
    state["basis"].append(word)
    if counter["live_cycle"] is not None:
        state["live_cycles"].append(counter["live_cycle"])
    save(HERE / "sparse_quotient_input.json", state)
    stable, pred, controls = image_domain(cones())
    finite = build(state, stable, pred, controls, 4)
    data = {"finite_words": len(state["basis"]), "finite_cycles": len(state["live_cycles"]),
            "finite_model_sha256": finite.digest(), "all_word_rank_proved": False,
            "all_onset_exclusion_proved": False, "representatives_closed": []}
    sources = (Path(__file__), HERE / "carry_width.py", HERE / "SPARSE_QUOTIENT_PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    data["artifact_sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                               for name in ("carry_width_input.json", "carry_width_validation.json", "sparse_quotient_input.json")}
    try:
        answer = solve(finite, HERE / "sparse_quotient_numeric.json")
    except AssertionError as error:
        data.update(status="unresolved", error=str(error))
        save(HERE / "sparse_quotient.json", data)
        print(json.dumps({"status": data["status"], "error": str(error)}), flush=True)
        return
    data["finite_status"] = answer["status"]
    if answer["status"] != "exact_feasible":
        data.update(status="finite_master_refuted", **answer)
        save(HERE / "sparse_quotient.json", data)
        print(json.dumps({"status": data["status"], "bound": answer["bound"]}), flush=True)
        return
    data["finite_values"] = [str(v) for v in answer["values"]]
    support = {key for key, v in zip(finite.variables, answer["values"]) if key[0] == "weight" and v != 0}
    data["support"] = sorted(support)
    f, s, p, r = [counter[k] for k in ("f", "s", "p", "r")]
    assert controls[s, p] == r
    case = (f, s & 1, p & 1, tested["complete_three_guard_control"]["forced_third_head"])
    g = augment(front_graph(graph(*case[:3], reverse_machine()), recognizer(1), f), *case)
    states = sorted(g["live"])
    ids = {node: i for i, node in enumerate(states)}
    ii, jj, edges = [], [], []
    for node in states:
        for target, a, b in g["edges"][node]:
            if target not in ids:
                continue
            row = Counter()
            if ("weight", p, node[1], b) in support:
                row["weight", p, node[1], b] += 1
            if ("weight", s, node[0], a) in support:
                row["weight", s, node[0], a] -= 1
            row = {key: v for key, v in row.items() if v}
            edges.append((node, target, a, b, row))
            if not row:
                ii.append(ids[node])
                jj.append(ids[target])
    matrix = coo_matrix(([1] * len(ii), (ii, jj)), shape=(len(states), len(states))).tocsr()
    count, labels = connected_components(matrix, directed=True, connection="strong")
    data.update(case=[f, s, p, r], live_states=len(states), live_edges=len(edges),
                identically_zero_edges=len(ii), quotient_components=int(count),
                full_state_components=[[list(node), int(labels[i])] for i, node in enumerate(states)])
    print(json.dumps({k: data[k] for k in ("live_states", "live_edges", "identically_zero_edges", "quotient_components")}), flush=True)
    if count > 10000:
        data.update(status="quotient_counted_fit_unperformed", solver_outcome=None)
        save(HERE / "sparse_quotient.json", data)
        return
    model = Model()
    for key in finite.variables:
        if key[0] == "offset" or key in support:
            model.var(key)
    for row, bound, label in zip(finite.rows, finite.rhs, finite.labels):
        terms = [(finite.variables[j], a) for j, a in row.items() if finite.variables[j][0] == "offset" or finite.variables[j] in support]
        model.row(terms, bound, ("finite", label))
    h = lambda node: ("potential", int(labels[ids[node]]))
    terms = [(("offset", p), 1), (("offset", s), -1), (h(g["start"]), -1)]
    q2, q3 = 15 * (p & 1), 15 * case[-1]
    for a in PREFIXES[p & 1]:
        q3, _ = generator_action(a, q3, 4)
    for a in PREFIXES[s & 1]:
        key = ("weight", p, q2, a)
        if key in support:
            terms.append((key, 1))
        q2, b = generator_action(a, q2, 4)
        q3, _ = generator_action(b, q3, 4)
    for node, a, target, b in g["prefix_edges"]:
        for key, coefficient in ((("weight", p, node[1], b), 1), (("weight", s, node[0], a), -1)):
            if key in support:
                terms.append((key, coefficient))
    model.row(terms, 0, ("initial", f, s, p, r))
    for node, target, a, b, row in edges:
        model.row([(h(node), 1), (h(target), -1), *row.items()], 0, ("edge", node, target, a, b))
    for terminal in sorted(g["terminals"]):
        terms = [(h(terminal), 1)]
        key = ("weight", p, 0, 0)
        if key in support:
            terms.append((key, -2))
        model.row(terms, -int(s & 1 == 0 and p & 1 == 1), ("terminal", terminal))
    data.update(quotient_variables=len(model.variables), quotient_inequalities=len(model.rows), quotient_model_sha256=model.digest())
    try:
        result = solve(model, HERE / "sparse_quotient_case_numeric.json")
    except AssertionError as error:
        data.update(status="quotient_fit_unresolved", error=str(error), solver_outcome=None)
    else:
        data.update(status="producer_quotient_" + result["status"], quotient_solver=result)
        if "values" in result:
            data["quotient_solver"]["values"] = [str(v) for v in result["values"]]
    save(HERE / "sparse_quotient.json", data)
    print(json.dumps({"status": data["status"], "quotient_variables": len(model.variables), "quotient_inequalities": len(model.rows)}), flush=True)


if __name__ == "__main__":
    main()
