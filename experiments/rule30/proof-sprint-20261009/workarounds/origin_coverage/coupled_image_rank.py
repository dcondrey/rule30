from __future__ import annotations

import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from coupled_birth_rank import Model, action_graph, basis, cones, features, full_control, path_to, path_out, rank_value, exact_feasible
from coupled_universal_rank import exact_certificate, recover_dual
from left_rank import PREFIXES, dual, phi, generator_action

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def image_domain(cone_rows):
    edges = {(x["s"], x["p"]): x["r"] for x in cone_rows}
    stable = {p for s, p in edges}
    assert {p for s, p in edges if s in stable} == stable
    predecessors = {s: {f & 1 for f, p in edges if p == s and f in stable} for s in stable}
    return stable, predecessors, {edge: r for edge, r in edges.items() if edge[0] in stable}


def image_graph(f, d, e):
    graph = action_graph(d, e)
    start = graph["start"]
    prefix_edges = []
    for a in PREFIXES[f]:
        target, _, b = next(edge for edge in graph["edges"][start] if edge[1] == a)
        prefix_edges.append((start, a, target, b))
        start = target
    live, queue = {start}, deque([start])
    while queue:
        for target, a, b in graph["edges"][queue.popleft()]:
            if target in graph["live"] and target not in live:
                live.add(target)
                queue.append(target)
    assert graph["terminals"] <= live
    return {**graph, "start": start, "live": live, "prefix_edges": prefix_edges}


def necessary_words():
    saved = json.loads((HERE / "coupled_refinement_state.json").read_text())
    words = {tuple(case["word"]): case for case in basis()+saved["basis"]}
    for case in list(words.values()):
        current = tuple(case["word"])
        for _ in range(4):
            first = dual(current)
            if first is None:
                break
            current = first[1]
            first, second = dual(current), None
            if first is not None:
                second = dual(first[1])
            if second is not None:
                words[current] = {"word": list(current), "following": list(first[1]),
                                  "branches": [first[0], second[0]]}
    return [words[word] for word in sorted(words, key=lambda w: (len(w), w))
            if tuple(word[:4]) in PREFIXES]


def necessary_model(words, stable, predecessors, edges, cycles=()):
    model = Model()
    for s in sorted(stable):
        model.var(("offset", s))
        for q, a in product(range(16), range(3)):
            model.var(("weight", s, q, a))
    for i, case in enumerate(words):
        word, following = tuple(case["word"]), tuple(case["following"])
        f = PREFIXES.index(word[:4])
        d, e = case["branches"]
        assert phi(word) == 0 and dual(word) == (d, following) and dual(following)[0] == e
        before, after = features(word, d), features(following, e)
        for (s, p), r in sorted(edges.items()):
            if f not in predecessors[s] or (s & 1, p & 1) != (d, e):
                continue
            terms = [(("offset", p), 1), (("offset", s), -1)]
            terms += [(("weight", p, q, a), n) for (q, a), n in after.items()]
            terms += [(("weight", s, q, a), -n) for (q, a), n in before.items()]
            model.row(terms, -int(d == 0 and e == 1), ("transition", i, f, s, p, r))
    for i, cycle in enumerate(cycles):
        f, s, p = cycle["f"], cycle["s"], cycle["p"]
        assert f in predecessors[s] and (s, p) in edges
        terms = []
        for source, a, target, b in cycle["edges"]:
            terms += [(("weight", p, source[1], b), 1), (("weight", s, source[0], a), -1)]
        model.row(terms, 0, ("live_cycle", i, f, s, p, cycle["r"]))
    for s in sorted(stable):
        for q, a in product(range(16), range(3)):
            model.row([(("weight", s, q, a), -1)], 0, ("nonnegative", s, q, a))
    return model


def validate(model, values, f, s, p, r):
    d, e = s & 1, p & 1
    g = image_graph(f, d, e)
    w = lambda control, q, a: values[model.indices["weight", control, q, a]]
    initial = values[model.indices["offset", p]]-values[model.indices["offset", s]]
    q = 15*e
    for a in PREFIXES[d]:
        initial += w(p, q, a)
        q, _ = generator_action(a, q, 4)
    for source, a, target, b in g["prefix_edges"]:
        initial += w(p, source[1], b)-w(s, source[0], a)
    start, live = g["start"], g["live"]
    distance, predecessor, depth = {start: initial}, {}, {start: 0}
    queue, queued = deque([start]), {start}
    cycle_word, cycle_certificate = None, None
    while queue and cycle_word is None:
        source = queue.popleft()
        queued.remove(source)
        for target, a, b in g["edges"][source]:
            if target not in live:
                continue
            cost = w(p, source[1], b)-w(s, source[0], a)
            candidate = distance[source]+cost
            if target not in distance or candidate > distance[target]:
                distance[target] = candidate
                predecessor[target] = (source, a, cost)
                depth[target] = depth[source]+1
                if depth[target] >= len(live):
                    node = target
                    for _ in live:
                        node = predecessor[node][0]
                    base, cycle, cycle_edges, gain = node, [], [], Fraction(0)
                    while True:
                        target_node = node
                        node, letter, delta = predecessor[node]
                        emitted = generator_action(letter, node[0], 4)[1]
                        cycle_edges.append((list(node), letter, list(target_node), emitted))
                        cycle.append(letter)
                        gain += delta
                        if node == base:
                            break
                    assert gain > 0
                    cycle = tuple(reversed(cycle))
                    prefix, suffix = PREFIXES[f]+path_to(g, base), path_out(g, base)
                    cycle_certificate = {"f": f, "s": s, "p": p, "r": r, "base": list(base),
                                         "edges": list(reversed(cycle_edges)),
                                         "prefix": list(prefix), "suffix": list(suffix)}
                    trial = prefix+suffix
                    following = dual(trial)
                    assert following is not None
                    diff = rank_value(model, values, p, following[1])-rank_value(model, values, s, trial)
                    bound = -int(d == 0 and e == 1)
                    repeats = max(1, int((bound-diff)//gain)+1)
                    cycle_word = prefix+cycle*repeats+suffix
                    break
                if target not in queued:
                    queued.add(target)
                    queue.append(target)
    bound = -int(d == 0 and e == 1)
    if cycle_word is None:
        assert set(distance) == live
        maximum = max(distance[t]-2*w(p, 0, 0) for t in g["terminals"])
        if maximum <= bound:
            return {"f": f, "s": s, "p": p, "r": r, "maximum": str(maximum),
                    "potential": [[list(t), str(distance[t])] for t in sorted(live)]}, None
        node = next(t for t in g["terminals"] if distance[t]-2*w(p, 0, 0) == maximum)
        letters = []
        while node != start:
            node, a, cost = predecessor[node]
            letters.append(a)
        cycle_word = PREFIXES[f]+tuple(reversed(letters))
    first = dual(cycle_word)
    assert phi(cycle_word) == 0 and cycle_word[-1] != 0 and first is not None and first[0] == d
    second = dual(first[1])
    assert second is not None and second[0] == e
    diff = rank_value(model, values, p, first[1])-rank_value(model, values, s, cycle_word)
    assert diff > bound
    return {"f": f, "s": s, "p": p, "r": r, "difference": str(diff), "bound": bound,
            "word": list(cycle_word), "following": list(first[1]), "branches": [d, e],
            "live_cycle": cycle_certificate}, cycle_word


def solve_table(model):
    certificate_path = HERE / "coupled_image_dual_attempt.json"
    if certificate_path.exists():
        certificate = json.loads(certificate_path.read_text())
        if certificate.get("model_sha256") == model.digest() and "exact_support" in certificate:
            support = [(x["row"], Fraction(x["weight"])) for x in certificate["exact_support"]]
            bound = exact_certificate(model, support)
            assert str(bound) == certificate["exact_bound"]
            return {"status": "exact_infeasible", "bound": str(bound), "witness": certificate["exact_support"]}
    A, b = model.sparse(), np.array(model.rhs, dtype=float)
    objective = np.array([float(k[0] == "weight") for k in model.variables])
    primal = linprog(objective, A_ub=A, b_ub=b, bounds=[(None, None)]*len(objective), method="highs",
                     options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9})
    attempt = {"model_sha256": model.digest(), "status": primal.status, "message": primal.message}
    if primal.success:
        values = [Fraction(float(x)).limit_denominator(10**8) for x in primal.x]
        attempt.update(values=[str(x) for x in values], floating_values=[repr(float(x)) for x in primal.x])
        (HERE / "coupled_image_numeric_latest.json").write_text(json.dumps(attempt, indent=2)+"\n")
        try:
            exact_feasible(model, values)
        except AssertionError:
            active = {j for j, v in enumerate(primal.x) if abs(v) > 1e-10}
            equations = []
            for row, rhs in zip(model.rows, model.rhs):
                if abs(sum(a*primal.x[j] for j, a in row.items())-rhs) < 1e-10:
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
                    assert rhs == 0, "numerically selected active equations are inconsistent"
            assert set(pivots) == active, "active-face recovery is underdetermined"
            values = [Fraction(0)]*len(objective)
            for pivot in sorted(pivots, reverse=True):
                row, rhs = pivots[pivot]
                values[pivot] = rhs-sum(x*values[j] for j, x in row.items() if j != pivot)
            exact_feasible(model, values)
            print(json.dumps({"exact_active_face_recovered": len(pivots)}), flush=True)
        return {"status": "exact_feasible", "values": [str(x) for x in values]}
    assert primal.status == 2, "no mathematical resolution from optimizer"
    eq = vstack([A.transpose(), csr_matrix(b.reshape(1, -1))], format="csr")
    target = np.zeros(len(objective)+1)
    target[-1] = -1
    result = linprog(np.ones(len(model.rows)), A_eq=eq, b_eq=target, bounds=(0, None), method="highs",
                     options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9})
    assert result.success
    selected = [i for i, x in enumerate(result.x) if x > 1e-10]
    support = [(i, Fraction(float(result.x[i])).limit_denominator(10**8)) for i in selected]
    try:
        bound = exact_certificate(model, support)
    except AssertionError:
        support = recover_dual(model, selected, [result.x[i] for i in selected])
        bound = exact_certificate(model, support)
    return {"status": "exact_infeasible", "bound": str(bound),
            "witness": [{"row": i, "weight": str(x), "label": model.labels[i]} for i, x in support]}


def main():
    cone_rows = cones()
    stable, predecessors, edges = image_domain(cone_rows)
    graphs = {(f, d, e): image_graph(f, d, e) for f, d, e in product(range(2), repeat=3)}
    checkpoint_path = HERE / "coupled_image_refinement.json"
    if checkpoint_path.exists():
        saved = json.loads(checkpoint_path.read_text())
        words, cycles, refinements = saved["basis"], saved["live_cycles"], saved["refinements"]
        assert necessary_model(words, stable, predecessors, edges, cycles).digest() == saved["model_sha256"]
    else:
        words, cycles, refinements = necessary_words(), [], []
    while True:
        model = necessary_model(words, stable, predecessors, edges, cycles)
        saved = {"basis": words, "live_cycles": cycles, "refinements": refinements,
                 "model_sha256": model.digest()}
        checkpoint_path.write_text(json.dumps(saved, indent=2)+"\n")
        print(json.dumps({"refinement": len(refinements), "variables": len(model.variables),
                          "inequalities": len(model.rows), "words": len(words)}), flush=True)
        answer = solve_table(model)
        certs, counter = [], None
        if answer["status"] != "exact_feasible":
            break
        values = list(map(Fraction, answer["values"]))
        for (s, p), r in sorted(edges.items()):
            for f in sorted(predecessors[s]):
                cert, word = validate(model, values, f, s, p, r)
                if word is not None:
                    counter = cert
                    break
                certs.append(cert)
            if counter is not None:
                break
        if counter is None:
            break
        print(json.dumps({"counter_prefix": [counter["s"], counter["p"]], "f": counter["f"],
                          "counter_length": len(counter["word"]), "difference": counter["difference"],
                          "bound": counter["bound"]}), flush=True)
        assert counter["word"] not in [case["word"] for case in words]
        words.append({key: counter[key] for key in ("word", "following", "branches")})
        counter["candidate_values"] = answer["values"]
        counter["complete_coupled_control"] = full_control(counter, counter["s"], counter["r"])
        refinements.append(counter)
        if counter["live_cycle"] is not None:
            cycles.append(counter["live_cycle"])
    data = {"stable_controls": sorted(stable), "right_cones": cone_rows,
            "predecessor_heads": [[s, sorted(predecessors[s])] for s in sorted(stable)],
            "graph_counts": [[list(case), list(g["start"]), len(g["live"]),
                              sum(t in g["live"] for s in g["live"] for t,a,b in g["edges"][s]),
                              len(g["terminals"])] for case,g in graphs.items()],
            "basis": words, "refinements": refinements, "live_cycles": cycles,
            "variables": len(model.variables), "inequalities": len(model.rows),
            "model_sha256": model.digest(), "all_word_rank_proved": False,
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "prefix_edges_are_one_orbit": False}
    data["bounded_model"] = answer
    data["complete_coupled_controls"] = []
    if answer["status"] == "exact_feasible":
        data["universal_validation"] = {"verified_by_producer": counter is None, "certificates": certs,
                                        "counterexample": counter}
        if counter is not None:
            data["complete_coupled_controls"] = [full_control(counter, counter["s"], counter["r"])]
    if answer["status"] == "exact_infeasible":
        controls = {(item["label"][1], item["label"][3], item["label"][5])
                    for item in answer["witness"] if item["label"][0] == "transition"}
        data["complete_coupled_controls"] = [full_control(words[i], s, r) for i, s, r in sorted(controls)]
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in (Path(__file__), HERE / "coupled_birth_rank.py", HERE / "left_rank.py",
                                       HERE / "PREREGISTRATION.md")}
    (HERE / "coupled_image_rank.json").write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps({"status": answer["status"], "words": len(words), "persistent_controls": len(stable),
                      "prefix_edges": len(edges), "predecessor_head_sizes": dict(Counter(map(len, predecessors.values()))),
                      "witness_rows": len(answer.get("witness", []))}), flush=True)


if __name__ == "__main__":
    main()
