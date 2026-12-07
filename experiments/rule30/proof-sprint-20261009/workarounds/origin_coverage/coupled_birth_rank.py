from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "experiments/rule30/tp3-action-rank"))
from action_rank import Model, solve, exact_feasible
import numpy as np
from scipy.optimize import linprog
from left_rank import dual, phi, generator_action, word_action, PREFIXES
from left_guard import left_step
from period3_signature import signature
from origin_defects import driven, full_history

CONTROLS = tuple(s for s in range(128) if s & 3)


def features(word, d):
    q, counts = 15*d, Counter()
    for a in word:
        counts[q, a] += 1
        q, _ = generator_action(a, q, 4)
    assert q == 0
    return counts


def basis():
    words = set()
    for n in range(1, 11):
        for rest in product(range(3), repeat=n-1):
            for last in (1, 2):
                word = rest+(last,)
                if phi(word) == 0:
                    words.add(word)
    saved = json.loads((HERE / "left_rank.json").read_text())
    for case in saved["flat_change_cases"]:
        words.update(tuple(w) for w in case["word_chain"])
    guard = json.loads((HERE / "left_guard.json").read_text())
    for name in ("dominance_witness", "longest_census_trajectory"):
        case = guard["factor_rank_probe"][name]
        run = case.get("trajectory", case)
        words.update(tuple(reversed(w)) for w in run["words"])
    seeds = sorted(words)
    for word in seeds:
        current = word
        for _ in range(3):
            first = dual(current)
            if first is None:
                break
            words.add(first[1])
            current = first[1]
    result = []
    for word in sorted(words, key=lambda w: (len(w), w)):
        first = dual(word)
        if phi(word) or first is None:
            continue
        d, following = first
        second = dual(following)
        if second is None:
            continue
        e = second[0]
        result.append({"word": list(word), "following": list(following), "branches": [d, e]})
    return result


def cones():
    result = []
    for s in CONTROLS:
        for r in range(16):
            seed = s+(r << 7)
            rows = driven(seed, 4)
            p = rows[-1] & 127
            assert p & 3
            result.append({"s": s, "r": r, "p": p})
    return result


def make_model(words, cone_rows, prefix_only=False, cycles=()):
    model = Model()
    for s in CONTROLS:
        model.var(("offset", s))
        for q, a in product(range(16), range(3)):
            model.var(("weight", s, q, a))
    unique = {}
    for c in cone_rows:
        unique.setdefault((c["s"], c["p"]), c["r"])
    for i, case in enumerate(words):
        if prefix_only and tuple(case["word"][:4]) not in ((2, 0, 0, 0), (2, 0, 0, 2)):
            continue
        d, e = case["branches"]
        before, after = features(case["word"], d), features(case["following"], e)
        for (s, p), r in sorted(unique.items()):
            if (s & 1, p & 1) != (d, e):
                continue
            terms = [(("offset", p), 1), (("offset", s), -1)]
            terms += [(("weight", p, q, a), count) for (q, a), count in after.items()]
            terms += [(("weight", s, q, a), -count) for (q, a), count in before.items()]
            birth = int(d == 0 and e == 1)
            model.row(terms, -birth, ("transition", i, s, p, r))
    for i, cycle in enumerate(cycles):
        s, p = cycle["s"], cycle["p"]
        terms = []
        for source, a, target, b in cycle["edges"]:
            terms += [(("weight", p, source[1], b), 1), (("weight", s, source[0], a), -1)]
        model.row(terms, 0, ("live_cycle", i, s, p, cycle["r"]))
    for s in CONTROLS:
        for q, a in product(range(16), range(3)):
            key = ("weight", s, q, a)
            model.row([(key, -1)], 0, ("nonnegative", s, q, a))
    return model


def action_graph(d, e):
    q2, _ = word_action(PREFIXES[d], 15*e, 4)
    start = (15*d, q2, 3, 3)
    reached, queue, edges, reverse = {start}, deque([start]), {}, {}
    while queue:
        state = queue.popleft()
        q1, q2, i1, i2 = state
        outgoing = []
        for a in range(3):
            if (i2 in (0, 1) and a == 1) or (i1, i2, a) == (2, 2, 0):
                continue
            r1, b = generator_action(a, q1, 4)
            r2, _ = generator_action(b, q2, 4)
            target = (r1, r2, i2, a)
            outgoing.append((target, a, b))
            reverse.setdefault(target, []).append(state)
            if target not in reached:
                reached.add(target)
                queue.append(target)
        edges[state] = outgoing
    terminals = {s for s in reached if s[:2] == (0, 0) and s[3] in (1, 2) and s[2:4] != (2, 2)}
    live, queue = set(terminals), deque(terminals)
    while queue:
        for s in reverse.get(queue.popleft(), ()):
            if s not in live:
                live.add(s)
                queue.append(s)
    assert start in live
    return {"start": start, "edges": edges, "live": live, "terminals": terminals}


def path_to(graph, target):
    start = graph["start"]
    queue, predecessor = deque([start]), {start: None}
    while queue:
        s = queue.popleft()
        if s == target:
            word = []
            while s != start:
                s, a = predecessor[s]
                word.append(a)
            return tuple(reversed(word))
        for t, a, b in graph["edges"][s]:
            if t in graph["live"] and t not in predecessor:
                predecessor[t] = (s, a)
                queue.append(t)
    raise AssertionError("unreachable live state")


def path_out(graph, start):
    queue, predecessor = deque([start]), {start: None}
    while queue:
        s = queue.popleft()
        if s in graph["terminals"]:
            word = []
            while s != start:
                s, a = predecessor[s]
                word.append(a)
            return tuple(reversed(word))
        for t, a, b in graph["edges"][s]:
            if t in graph["live"] and t not in predecessor:
                predecessor[t] = (s, a)
                queue.append(t)
    raise AssertionError("no terminal continuation")


def rank_value(model, values, s, word):
    total = values[model.indices[("offset", s)]]
    for (q, a), count in features(word, s & 1).items():
        total += count*values[model.indices[("weight", s, q, a)]]
    return total


def validate_edge(model, values, graph, s, p, r):
    d, e = s & 1, p & 1
    w = lambda control, q, a: values[model.indices[("weight", control, q, a)]]
    initial_cost = values[model.indices[("offset", p)]]-values[model.indices[("offset", s)]]
    q = 15*e
    for a in PREFIXES[d]:
        initial_cost += w(p, q, a)
        q, _ = generator_action(a, q, 4)
    start, live = graph["start"], graph["live"]
    distance, predecessor, depth = {start: initial_cost}, {}, {start: 0}
    queue, queued = deque([start]), {start}
    cycle_word, cycle_certificate = None, None
    while queue and cycle_word is None:
        source = queue.popleft()
        queued.remove(source)
        for target, a, b in graph["edges"][source]:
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
                    prefix, suffix = path_to(graph, base), path_out(graph, base)
                    cycle_certificate = {"s": s, "p": p, "r": r, "base": list(base),
                                         "edges": list(reversed(cycle_edges)),
                                         "prefix": list(prefix), "suffix": list(suffix)}
                    trial = prefix+suffix
                    f = dual(trial)
                    assert f is not None
                    diff = rank_value(model, values, p, f[1])-rank_value(model, values, s, trial)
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
        maximum = max(distance[t]-2*w(p, 0, 0) for t in graph["terminals"])
        if maximum <= bound:
            return {"s": s, "p": p, "r": r, "maximum": str(maximum),
                    "potential": [[list(t), str(distance[t])] for t in sorted(live)]}, None
        node = next(t for t in graph["terminals"] if distance[t]-2*w(p, 0, 0) == maximum)
        letters = []
        while node != start:
            node, a, cost = predecessor[node]
            letters.append(a)
        cycle_word = tuple(reversed(letters))
    first = dual(cycle_word)
    assert phi(cycle_word) == 0 and cycle_word[-1] != 0 and first is not None and first[0] == d
    second = dual(first[1])
    assert second is not None and second[0] == e
    diff = rank_value(model, values, p, first[1])-rank_value(model, values, s, cycle_word)
    assert diff > bound
    return {"s": s, "p": p, "r": r, "difference": str(diff), "bound": bound,
            "word": list(cycle_word), "following": list(first[1]), "branches": [d, e],
            "live_cycle": cycle_certificate}, cycle_word


def universal(model, answer, cone_rows):
    values = list(map(Fraction, answer["values"]))
    graphs = {case: action_graph(*case) for case in product(range(2), repeat=2)}
    unique = {}
    for c in cone_rows:
        unique.setdefault((c["s"], c["p"]), c["r"])
    certificates = []
    for (s, p), r in sorted(unique.items()):
        cert, counterword = validate_edge(model, values, graphs[s & 1, p & 1], s, p, r)
        if counterword is not None:
            return {"verified_by_producer": False, "counterexample": cert}, cert
        certificates.append(cert)
    return {"verified_by_producer": True, "certificates": certificates,
            "graph_live_states": [[list(case), len(g["live"])] for case, g in graphs.items()]}, None


def full_control(case, s, r):
    word = tuple(case["word"])
    left = [signature(tuple(reversed(word)))]
    for t in range(8):
        left.append(left_step(left[-1], (12 >> (t % 4)) & 1))
    right = driven(s+(r << 7), 8)
    assert [left[4*k] & 1 for k in range(2)] == [right[4*k] & 1 for k in range(2)] == case["branches"]
    width = left[0].bit_length()
    initial = sum((left[0] >> j & 1) << (width-1-j) for j in range(width))
    initial |= right[0] << (width+1)
    full = full_history(initial, 8)
    assert all((row >> (width+t) & 1) == ((12 >> (t % 4)) & 1) for t, row in enumerate(full))
    return {"word": list(word), "following": case["following"], "branches": case["branches"],
            "s": s, "r": r, "initial_low_position": -width,
            "left_rows_hex": [hex(z) for z in left], "right_rows_hex": [hex(z) for z in right],
            "full_rows_hex": [hex(z) for z in full], "center_matches_through": 8,
            "singleton_origin": False, "infinite_center_compatibility": False}


def run_model(words, cone_rows, prefix_only):
    model = make_model(words, cone_rows, prefix_only)
    print(json.dumps({"prefix_only": prefix_only, "variables": len(model.variables),
                      "inequalities": len(model.rows)}), flush=True)
    answer = solve(model)
    answer.update({"prefix_only": prefix_only, "variables": len(model.variables),
                   "inequalities": len(model.rows), "model_sha256": model.digest()})
    print(json.dumps({key: value for key, value in answer.items() if key not in ("values", "witness")}), flush=True)
    return answer


def solve_exact(model):
    A = model.sparse()
    objective = np.array([float(key[0] == "weight") for key in model.variables])
    result = linprog(objective, A_ub=A, b_ub=np.asarray(model.rhs, dtype=float),
                     bounds=[(None, None)]*len(model.variables), method="highs",
                     options={"dual_feasibility_tolerance": 1e-9, "primal_feasibility_tolerance": 1e-9})
    if result.status == 2:
        return solve(model)
    assert result.success, (result.status, result.message)
    values = [Fraction(float(x)).limit_denominator(10**6) for x in result.x]
    violations = [(i, sum(Fraction(c)*values[j] for j, c in row.items())-b)
                  for i, (row, b) in enumerate(zip(model.rows, model.rhs))
                  if sum(Fraction(c)*values[j] for j, c in row.items()) > b]
    if violations:
        rejection = {"model_sha256": model.digest(), "values": [str(x) for x in values],
                     "floating_values": [repr(float(x)) for x in result.x],
                     "violations": [[i, str(delta), model.labels[i]] for i, delta in violations]}
        (HERE / "coupled_numeric_rejection.json").write_text(json.dumps(rejection, indent=2)+"\n")
        active = {j for j, x in enumerate(result.x) if abs(x) > 1e-9}
        equations = []
        for row, b in zip(model.rows, model.rhs):
            residual = sum(c*float(result.x[j]) for j, c in row.items())-b
            if abs(residual) < 1e-8:
                reduced = {j: Fraction(c) for j, c in row.items() if j in active}
                if reduced:
                    equations.append((reduced, Fraction(b)))
        pivots = {}
        for row, b in sorted(equations, key=lambda item: len(item[0])):
            row = dict(row)
            while row:
                pivot = min(row)
                factor = row[pivot]
                if pivot not in pivots:
                    row = {j: x/factor for j, x in row.items()}
                    pivots[pivot] = (row, b/factor)
                    break
                previous, rhs = pivots[pivot]
                for j, x in previous.items():
                    following = row.get(j, Fraction(0))-factor*x
                    if following:
                        row[j] = following
                    else:
                        row.pop(j, None)
                b -= factor*rhs
            if not row:
                assert b == 0, "numerically active equations are not exactly consistent"
        assert set(pivots) == active, "exact active-face recovery is underdetermined"
        values = [Fraction(0)]*len(model.variables)
        for pivot in sorted(pivots, reverse=True):
            row, b = pivots[pivot]
            values[pivot] = b-sum(x*values[j] for j, x in row.items() if j != pivot)
        exact_feasible(model, values)
        print(json.dumps({"exact_active_face_recovered": len(pivots)}), flush=True)
    exact_feasible(model, values)
    return {"status": "exact_feasible", "values": [str(x) for x in values]}


def main():
    if "--resume" in sys.argv:
        checkpoint = json.loads((HERE / "coupled_refinement_state.json").read_text())
        words, cone_rows = checkpoint["basis"], checkpoint["right_cones"]
        refinement = checkpoint["counterexample_refinements"]
        cycles = checkpoint.get("live_cycles", [])
        assert make_model(words, cone_rows, cycles=cycles).digest() == checkpoint["model_sha256"]
    else:
        words, cone_rows = basis(), cones()
        refinement = []
        cycles = []
    print(json.dumps({"basis_words": len(words), "right_cones": len(cone_rows)}), flush=True)
    universal_answer = None
    while True:
        model = make_model(words, cone_rows, cycles=cycles)
        checkpoint = {"basis": words, "right_cones": cone_rows, "counterexample_refinements": refinement,
                      "live_cycles": cycles, "model_sha256": model.digest(),
                      "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
        (HERE / "coupled_refinement_state.json").write_text(json.dumps(checkpoint, indent=2)+"\n")
        print(json.dumps({"refinement": len(refinement), "words": len(words), "variables": len(model.variables),
                          "inequalities": len(model.rows)}), flush=True)
        answer = solve_exact(model)
        answer.update({"prefix_only": False, "variables": len(model.variables),
                       "inequalities": len(model.rows), "model_sha256": model.digest()})
        print(json.dumps({"refinement": len(refinement), "status": answer["status"]}), flush=True)
        if answer["status"] != "exact_feasible":
            break
        universal_answer, counter = universal(model, answer, cone_rows)
        if counter is None:
            print(json.dumps({"universal_potential_found": True}), flush=True)
            break
        print(json.dumps({"counter_prefix": [counter["s"], counter["p"]], "counter_length": len(counter["word"]),
                          "difference": counter["difference"], "bound": counter["bound"]}), flush=True)
        assert counter["word"] not in [case["word"] for case in words]
        words.append({key: counter[key] for key in ("word", "following", "branches")})
        counter["candidate_values"] = answer["values"]
        if counter["live_cycle"] is not None:
            cycles.append(counter["live_cycle"])
        refinement.append(counter)
    prefix_answer = None
    controls = {}
    for result in (answer, prefix_answer):
        if result is None or result["status"] != "exact_infeasible":
            continue
        for item in result["witness"]:
            label = item["label"]
            if label[0] == "transition":
                _, i, s, p, r = label
                controls.setdefault((i, s, r), full_control(words[i], s, r))
    sources = [Path(__file__), HERE / "PREREGISTRATION.md", HERE / "left_rank.py", HERE / "left_guard.py",
               HERE / "origin_defects.py", ROOT / "experiments/rule30/tp3-action-rank/action_rank.py",
               ROOT / "experiments/rule30/period3_011_zero_tail_dual.py", ROOT / "experiments/rule30/period3_signature.py"]
    data = {"rank_formula": "psi_s+sum_i W_(s,q_i,a_i); q starts at 15*(s mod2), W>=0",
            "strict_events": "lawful head births 0->1", "basis": words, "right_cones": cone_rows,
            "bounded_model": answer, "mandatory_prefix_bounded_model": prefix_answer,
            "universal_validation": universal_answer, "counterexample_refinements": refinement,
            "live_cycles": cycles,
            "complete_coupled_controls": list(controls.values()),
            "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            "input_artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                                      for name in ("left_guard.json", "left_rank.json")}}
    (HERE / "coupled_birth_rank.json").write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps({"status": answer["status"], "prefix_status": prefix_answer and prefix_answer["status"],
                      "controls": len(controls), "all_onset_exclusion_proved": False}), flush=True)


if __name__ == "__main__":
    main()
