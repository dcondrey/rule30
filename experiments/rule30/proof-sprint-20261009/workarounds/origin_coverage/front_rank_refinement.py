from __future__ import annotations

import argparse
import hashlib
import json
from collections import deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from coupled_birth_rank import cones, full_control, rank_value, exact_feasible
from coupled_image_rank import image_domain, necessary_model
from coupled_universal_rank import exact_certificate
from first_image_rank import graph, path, solve
from front_word_rank import recognizer, front_graph
from left_guard import signature
from left_rank import PREFIXES, dual, generator_action, phi
from moving_front import top
from second_image_rank import reverse_machine
from second_origin_image import machine, member
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def validate(model, values, g, f, s, p, r):
    if g["empty"]:
        return {"f": f, "s": s, "p": p, "r": r, "empty": True}, None
    w = lambda control, q, a: values[model.indices["weight", control, q, a]]
    initial = values[model.indices["offset", p]] - values[model.indices["offset", s]]
    q = 15 * (p & 1)
    for a in PREFIXES[s & 1]:
        initial += w(p, q, a)
        q, _ = generator_action(a, q, 4)
    for source, a, target, b in g["prefix_edges"]:
        initial += w(p, source[1], b) - w(s, source[0], a)
    start, live = g["start"], g["live"]
    distance, parent = {start: initial}, {}
    todo, queued = deque([start]), {start}
    counterword, cycle_cert = None, None
    bound = -int(s & 1 == 0 and p & 1 == 1)
    while todo and counterword is None:
        source = todo.popleft()
        queued.remove(source)
        for target, a, b in g["edges"][source]:
            if target not in live:
                continue
            cost = w(p, source[1], b) - w(s, source[0], a)
            value = distance[source] + cost
            if target in distance and value <= distance[target]:
                continue
            distance[target], parent[target] = value, (source, a, cost)
            node, seen = target, set()
            while node in parent and node not in seen:
                seen.add(node)
                node = parent[node][0]
            if node in seen:
                base, letters, cycle_edges, gain = node, [], [], Fraction(0)
                while True:
                    end = node
                    node, letter, delta = parent[node]
                    emitted = generator_action(letter, node[0], 4)[1]
                    letters.append(letter)
                    cycle_edges.append((list(node), letter, list(end), emitted))
                    gain += delta
                    if node == base:
                        break
                if gain > 0:
                    prefix, suffix = PREFIXES[f] + path(g, start, base), path(g, base)
                    trial = prefix + suffix
                    first = dual(trial)
                    assert first is not None
                    diff = rank_value(model, values, p, first[1]) - rank_value(model, values, s, trial)
                    repeats = max(1, int((bound - diff) // gain) + 1)
                    counterword = prefix + tuple(reversed(letters)) * repeats + suffix
                    cycle_cert = {"f": f, "s": s, "p": p, "r": r, "base": list(base),
                                  "edges": list(reversed(cycle_edges)), "prefix": list(prefix), "suffix": list(suffix)}
                    break
            if target not in queued:
                queued.add(target)
                todo.append(target)
    if counterword is None:
        assert distance.keys() == live
        maximum = max(distance[t] - 2 * w(p, 0, 0) for t in g["terminals"])
        if maximum <= bound:
            return {"f": f, "s": s, "p": p, "r": r, "empty": False, "maximum": str(maximum),
                    "potential": [[list(t), str(distance[t])] for t in sorted(live)]}, None
        node = next(t for t in g["terminals"] if distance[t] - 2 * w(p, 0, 0) == maximum)
        letters = []
        while node != start:
            node, a, _ = parent[node]
            letters.append(a)
        counterword = PREFIXES[f] + tuple(reversed(letters))
    first = dual(counterword)
    assert first is not None and first[0] == s & 1 and dual(first[1])[0] == p & 1
    diff = rank_value(model, values, p, first[1]) - rank_value(model, values, s, counterword)
    assert diff > bound and phi(counterword) == 0
    return {"f": f, "s": s, "p": p, "r": r, "word": list(counterword), "following": list(first[1]),
            "branches": [s & 1, p & 1], "difference": str(diff), "bound": bound, "live_cycle": cycle_cert}, counterword


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--residue", type=int, choices=range(4), required=True)
    args = parser.parse_args()
    residue = args.residue
    cone_rows = cones()
    stable, pred, controls = image_domain(cone_rows)
    D, M = recognizer(residue), reverse_machine()
    graphs = {case: front_graph(graph(*case, M), D, case[0]) for case in product(range(2), repeat=3)}
    state_path = HERE / f"front_rank_state_{residue}.json"
    if state_path.exists():
        state = json.loads(state_path.read_text())
        words, cycles, history = [state[k] for k in ("basis", "live_cycles", "refinements")]
    else:
        language = machine()
        seed = json.loads((HERE / "first_image_refinement.json").read_text())["basis"]
        words = []
        for c in seed:
            u = tuple(c["word"])
            row = signature(tuple(reversed(u)))
            if len(u) >= 9 and row.bit_length() % 4 == residue and top(row) == (275, 379, 19, 123)[residue] and member(language, tuple(reversed(u))):
                words.append(c)
        cycles, history = [], []
    while True:
        model = necessary_model(words, stable, pred, controls, cycles)
        save(state_path, {"residue": residue, "basis": words, "live_cycles": cycles, "refinements": history,
                          "model_sha256": model.digest(), "rank_domain": "L2 intersected with complete actual nine-cell front and clock predicate"})
        print(json.dumps({"residue": residue, "words": len(words), "cycles": len(cycles), "variables": len(model.variables), "inequalities": len(model.rows)}), flush=True)
        final_path = HERE / f"front_rank_result_{residue}.json"
        saved = json.loads(final_path.read_text()) if final_path.exists() else {}
        exact_path = HERE / f"front_rank_exact_{residue}.json"
        exact = json.loads(exact_path.read_text()) if exact_path.exists() else {}
        if exact.get("status") == "exact_feasible" and exact.get("model_sha256") == model.digest():
            values = list(map(Fraction, exact["values"]))
            exact_feasible(model, values)
            answer = {"status": "exact_feasible", "values": values}
        elif saved.get("status") == "exact_infeasible" and saved.get("model_sha256") == model.digest():
            support = [(c["row"], Fraction(c["weight"])) for c in saved["witness"]]
            assert all(json.loads(json.dumps(model.labels[c["row"]])) == c["label"] for c in saved["witness"])
            assert str(exact_certificate(model, support)) == saved["bound"]
            answer = {k: saved[k] for k in ("status", "bound", "witness")}
        else:
            answer = solve(model, HERE / f"front_rank_numeric_{residue}_{len(history)}.json")
        certs, counter = [], None
        if answer["status"] == "exact_infeasible":
            break
        for (s, p), r in sorted(controls.items()):
            for f in sorted(pred[s]):
                cert, word = validate(model, answer["values"], graphs[f, s & 1, p & 1], f, s, p, r)
                if word is not None:
                    counter = cert
                    break
                certs.append(cert)
            if counter is not None:
                break
        if counter is None:
            break
        row = signature(tuple(reversed(word)))
        assert row.bit_length() % 4 == residue and top(row) == (275, 379, 19, 123)[residue]
        history.append({**counter, "candidate_rank_values": [str(x) for x in answer["values"]],
                        "complete_coupled_control": full_control(counter, counter["s"], counter["r"])})
        assert tuple(word) not in {tuple(c["word"]) for c in words}
        words.append({k: counter[k] for k in ("word", "following", "branches")})
        if counter["live_cycle"] is not None:
            cycles.append(counter["live_cycle"])
        print(json.dumps({"residue": residue, "counter": [counter[k] for k in ("f", "s", "p", "difference", "bound")]}), flush=True)
    data = {"residue": residue, "status": answer["status"], "basis": words, "live_cycles": cycles, "refinements": history,
            "variables": len(model.variables), "inequalities": len(model.rows), "model_sha256": model.digest(),
            "recognizer": D, "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)], "all_onset_exclusion_proved": False,
            "representatives_closed": [], "prefix_edges_are_one_orbit": False,
            "all_word_rank_proved": False,
            "producer_all_word_descent": counter is None and answer["status"] == "exact_feasible"}
    if answer["status"] == "exact_infeasible":
        data.update(bound=answer["bound"], witness=answer["witness"])
        required = {(x["label"][1], x["label"][3], x["label"][5]) for x in answer["witness"] if x["label"][0] == "transition"}
        data["complete_coupled_controls"] = [full_control(words[i], s, r) for i, s, r in sorted(required)]
    else:
        data.update(rank_values=[str(x) for x in answer["values"]], descent_certificates=certs)
    sources = (Path(__file__), HERE / "front_word_rank.py", HERE / "moving_front.py", HERE / "first_image_rank.py",
               HERE / "second_image_rank.py", HERE / "second_origin_image.py", HERE / "coupled_image_rank.py",
               HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / f"front_rank_result_{residue}.json", data)
    print(json.dumps({"residue": residue, "status": data["status"], "bound": data.get("bound")}), flush=True)


if __name__ == "__main__":
    main()
