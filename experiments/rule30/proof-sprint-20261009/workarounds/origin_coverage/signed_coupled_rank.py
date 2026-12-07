from __future__ import annotations

import hashlib
import json
import argparse
from collections import deque
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from coupled_birth_rank import Model, cones, exact_feasible, full_control
from coupled_image_rank import image_domain, necessary_model, necessary_words, validate
from left_rank import PREFIXES, generator_action

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def lower_graph(d):
    starts, prefixes = {}, {}
    for f in range(2):
        q, prefix = 15*d, []
        for a in PREFIXES[f]:
            prefix.append((q, a))
            q, _ = generator_action(a, q, 4)
        starts[f], prefixes[f] = (q, *PREFIXES[f][-2:]), prefix
    reached, todo, edges = set(starts.values()), deque(starts.values()), {}
    while todo:
        q, p1, p2 = state = todo.popleft()
        outgoing = []
        for a in range(3):
            if p2 in (0, 1) and a == 1 or (p1, p2, a) == (2, 2, 0):
                continue
            r, _ = generator_action(a, q, 4)
            target = (r, p2, a)
            outgoing.append((target, a))
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[state] = outgoing
    terminals = {s for s in reached if s[0] == 0 and s[2] in (1, 2) and s[1:] != (2, 2)}
    reverse = {}
    for s in reached:
        for t, a in edges[s]:
            reverse.setdefault(t, []).append(s)
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    assert set(starts.values()) <= live
    return {"starts": starts, "prefixes": prefixes, "edges": edges, "live": live, "terminals": terminals}


def make_model(words, cycles, stable, pred, edges):
    original = necessary_model(words, stable, pred, edges, cycles)
    model = Model()
    for key in original.variables:
        model.var(key)
    for row, rhs, label in zip(original.rows, original.rhs, original.labels):
        if label[0] != "nonnegative":
            model.row([(original.variables[j], a) for j, a in row.items()], rhs, label)
    graphs = {d: lower_graph(d) for d in range(2)}
    for s in sorted(stable):
        g = graphs[s & 1]
        h = lambda state: ("lower", s, state)
        for f in sorted(pred[s]):
            terms = [(h(g["starts"][f]), 1), (("offset", s), -1)]
            terms += [(("weight", s, q, a), -1) for q, a in g["prefixes"][f]]
            model.row(terms, 0, ("lower_initial", s, f))
        for state in sorted(g["live"]):
            for target, a in g["edges"][state]:
                if target in g["live"]:
                    model.row([(h(target), 1), (h(state), -1), (("weight", s, state[0], a), -1)],
                              0, ("lower_edge", s, state, a, target))
        for state in sorted(g["terminals"]):
            model.row([(h(state), -1)], 0, ("lower_terminal", s, state))
    for s in sorted(stable):
        for q, a in product(range(16), range(3)):
            w, norm = ("weight", s, q, a), ("norm", s, q, a)
            model.row([(w, 1), (norm, -1)], 0, ("norm_positive", s, q, a))
            model.row([(w, -1), (norm, -1)], 0, ("norm_negative", s, q, a))
    return model, graphs


def recover(model, floats):
    active = {j for j, x in enumerate(floats) if abs(x) > 1e-10}
    equations = []
    for row, rhs in zip(model.rows, model.rhs):
        if abs(sum(a*floats[j] for j, a in row.items())-rhs) < 1e-10:
            reduced = {j: Fraction(a) for j, a in row.items() if j in active}
            if reduced:
                equations.append((reduced, Fraction(rhs)))
    pivots = {}
    for row, rhs in sorted(equations, key=lambda item: len(item[0])):
        while row:
            pivot, factor = min(row), row[min(row)]
            if pivot not in pivots:
                pivots[pivot] = ({j: x/factor for j, x in row.items()}, rhs/factor)
                break
            previous, bound = pivots[pivot]
            for j, x in previous.items():
                following = row.get(j, Fraction(0))-factor*x
                if following:
                    row[j] = following
                else:
                    row.pop(j, None)
            rhs -= factor*bound
        if not row:
            assert rhs == 0, "numerical face inconsistent"
    assert set(pivots) == active, "numerical face underdetermined"
    values = [Fraction(0)]*len(floats)
    for pivot in sorted(pivots, reverse=True):
        row, rhs = pivots[pivot]
        values[pivot] = rhs-sum(x*values[j] for j, x in row.items() if j != pivot)
    exact_feasible(model, values)
    return values


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse-basis", action="store_true")
    args = parser.parse_args()
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    saved_path = HERE / ("signed_coupled_rank.json" if args.reuse_basis else "coupled_image_refinement.json")
    saved = json.loads(saved_path.read_text())
    words, cycles = saved["basis"], saved["live_cycles"]
    model, graphs = make_model(words, cycles, stable, pred, edges)
    print(json.dumps({"variables": len(model.variables), "inequalities": len(model.rows), "words": len(words),
                      "lower_graphs": [[d, len(g["live"]), sum(t in g["live"] for s in g["live"]
                                        for t,a in g["edges"][s]), len(g["terminals"])] for d,g in graphs.items()]}), flush=True)
    objective = np.array([float(k[0] == "norm") for k in model.variables])
    result = linprog(objective, A_ub=model.sparse(), b_ub=np.array(model.rhs,dtype=float),
                     bounds=[(None, None)]*len(objective), method="highs",
                     options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9})
    assert result.success, (result.status, result.message)
    values = [Fraction(float(x)).limit_denominator(10**8) for x in result.x]
    try:
        exact_feasible(model, values)
    except AssertionError:
        rejection = {"model_sha256": model.digest(), "floating_values": [repr(float(x)) for x in result.x],
                     "basis": words, "live_cycles": cycles}
        (HERE / "signed_coupled_numeric.json").write_text(json.dumps(rejection, indent=2)+"\n")
        values = recover(model, result.x)
    certs, counter = [], None
    for (s, p), r in sorted(edges.items()):
        for f in sorted(pred[s]):
            cert, word = validate(model, values, f, s, p, r)
            if word is not None:
                counter = cert
                break
            certs.append(cert)
        if counter is not None:
            break
    sources = (Path(__file__), HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py",
               HERE / "coupled_universal_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data = {"status": "exact_finite_candidate" if counter is not None else "producer_all_word_candidate",
            "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "basis": words, "live_cycles": cycles, "variables": len(model.variables), "inequalities": len(model.rows),
            "model_sha256": model.digest(), "rank_values": [str(x) for x in values[:49*len(stable)]],
            "negative_rank_weights": sum(values[model.indices[k]] < 0 for k in model.variables if k[0] == "weight"),
            "lower_bound": "0", "lower_certificates": [{"s":s,"potential":[[list(t),str(values[model.indices["lower",s,t]])]
                 for t in sorted(graphs[s & 1]["live"])]} for s in sorted(stable)],
            "descent_certificates": certs, "counterexample": counter,
            "complete_coupled_controls": [] if counter is None else [full_control(counter,counter["s"],counter["r"])],
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "prefix_edges_are_one_orbit": False,
            "source_sha256": {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    (HERE / "signed_coupled_rank.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps({"status":data["status"],"negative_weights":data["negative_rank_weights"],
                      "certified_descent_cases":len(certs), "counter":None if counter is None else
                      {k:counter[k] for k in ("f","s","p","difference","bound")}}),flush=True)


if __name__ == "__main__":
    main()
