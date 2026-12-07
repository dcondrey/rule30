from __future__ import annotations

import hashlib
import json
import argparse
from collections import deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from coupled_birth_rank import cones, full_control
from coupled_image_rank import image_domain, necessary_model
from first_image_rank import graph, validate
from left_rank import PREFIXES
from moving_front import at
from second_image_rank import reverse_machine
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def recognizer(residue):
    source = json.loads((HERE / "moving_front.json").read_text())
    expected = dict(source["eventual_clock_phase_fronts"])[residue]
    color = 1 if residue & 1 else 2
    patterns = {q: set() for q in range(4)}
    for c in source["five_letter_seed_orbits"]:
        if c["core"][0] != color:
            continue
        for q in range(4):
            n = 12 + q
            if (2 * n - int(color == 1)) % 4 == residue and at(c["front_orbit"], n - 5) == expected:
                patterns[q].add(tuple(reversed(c["core"])))
    prefixes = {()}
    for words in patterns.values():
        for word in words:
            prefixes.update(word[:i] for i in range(1, 6))

    def next_state(state, a):
        suffix, count = state
        word = suffix + (a,)
        suffix = max((p for p in prefixes if len(p) <= len(word) and (not p or word[-len(p):] == p)), key=len)
        count = count + 1 if count < 8 else 10 if count == 8 else 9 + (count - 9 + 1) % 4
        return suffix, count

    initial = ((), 0)
    states, ids, todo, edges = [initial], {initial: 0}, deque([initial]), []
    while todo:
        state = todo.popleft()
        targets = []
        for a in range(3):
            target = next_state(state, a)
            if target not in ids:
                ids[target] = len(states)
                states.append(target)
                todo.append(target)
            targets.append(ids[target])
        edges.append(targets)
    accepted = [s[1] >= 9 and s[0] in patterns[s[1] - 9] for s in states]
    partition = [int(b) for b in accepted]
    while True:
        keys = [(accepted[i], tuple(partition[t] for t in edges[i])) for i in range(len(states))]
        names = {key: i for i, key in enumerate(dict.fromkeys(keys))}
        updated = [names[key] for key in keys]
        if updated == partition:
            break
        partition = updated
    size = max(partition) + 1
    quotient = [None] * size
    final = [None] * size
    for i, group in enumerate(partition):
        row = [partition[t] for t in edges[i]]
        assert quotient[group] in (None, row) and final[group] in (None, accepted[i])
        quotient[group], final[group] = row, accepted[i]
    return {"residue": residue, "color": color, "patterns": [[q, [list(w) for w in sorted(patterns[q])]] for q in range(4)],
            "raw_states": [[list(s), count] for s, count in states], "raw_edges": edges, "raw_accepting": accepted,
            "partition": partition, "initial": partition[0], "edges": quotient, "accepting": final}


def automaton_step(D, state, a):
    return D["edges"][state][a]


def front_graph(base, D, f):
    state = D["initial"]
    for a in PREFIXES[f]:
        state = automaton_step(D, state, a)
    start = base["start"] + (state,)
    reached, todo, edges, reverse = {start}, deque([start]), {}, {}
    while todo:
        source = todo.popleft()
        outgoing = []
        for t, a, b in base["edges"][source[:-1]]:
            if t not in base["live"]:
                continue
            target = t + (automaton_step(D, source[-1], a),)
            outgoing.append((target, a, b))
            reverse.setdefault(target, []).append(source)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[source] = outgoing
    terminals = {s for s in reached if s[:-1] in base["terminals"] and D["accepting"][s[-1]]}
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    return {"start": start, "edges": edges, "live": live, "terminals": terminals,
            "prefix_edges": base["prefix_edges"], "empty": start not in live}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse-results", action="store_true")
    args = parser.parse_args()
    if args.reuse_results:
        from verify_front_word_rank import replay
        data = json.loads((HERE / "front_word_rank.json").read_text())
        data.setdefault("all_word_rank_proved", False)
        results, _, _, _ = replay(data, check_fingerprints=False)
        data["source_sha256"] = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in data["source_sha256"]}
        save(HERE / "front_word_rank.json", data)
        print(json.dumps({"cached_exact_replay": True, "results": results}), flush=True)
        return
    cone_rows = cones()
    stable, pred, controls = image_domain(cone_rows)
    model = necessary_model([], stable, pred, controls)
    M = reverse_machine()
    base = {case: graph(*case, M) for case in product(range(2), repeat=3)}
    results = []
    for residue in (1, 3):
        D = recognizer(residue)
        graphs = {case: front_graph(g, D, case[0]) for case, g in base.items()}
        counts = [[list(case), len(g["live"]), sum(t in g["live"] for s in g["live"] for t, a, b in g["edges"][s]),
                   len(g["terminals"])] for case, g in graphs.items()]
        print(json.dumps({"residue": residue, "raw_DFA_states": len(D["raw_states"]), "DFA_states": len(D["edges"]), "graphs": counts}), flush=True)
        trials = []
        for name in ("signed_second_image.json", "potential_face_candidate_4.json"):
            point = json.loads((HERE / name).read_text())
            named = {tuple(k): Fraction(v) for k, v in point["primal_values"] if k[0] in ("weight", "offset")}
            values = [named[key] for key in model.variables]
            certs, counter = [], None
            for (s, p), r in sorted(controls.items()):
                for f in sorted(pred[s]):
                    cert, word = validate(model, values, graphs[f, s & 1, p & 1], f, s, p, r)
                    if word is not None:
                        counter = cert
                        break
                    certs.append(cert)
                if counter is not None:
                    break
            trial = {"artifact": name, "all_word_descent_proved": counter is None, "descent_certificates": certs,
                     "counterexample": counter, "complete_coupled_control": None if counter is None else full_control(counter, counter["s"], counter["r"])}
            trials.append(trial)
            print(json.dumps({"residue": residue, "artifact": name, "cases": len(certs), "counter": None if counter is None else
                              {k: counter[k] for k in ("f", "s", "p", "difference", "bound", "word")}}), flush=True)
        results.append({"residue": residue, "recognizer": D, "graph_counts": counts, "trials": trials})
    sources = (Path(__file__), HERE / "moving_front.py", HERE / "second_image_rank.py", HERE / "first_image_rank.py",
               HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data = {"results": results, "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)], "all_onset_exclusion_proved": False,
            "representatives_closed": [], "color2_tested": False, "prefix_edges_are_one_orbit": False,
            "all_word_rank_proved": False,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    save(HERE / "front_word_rank.json", data)


if __name__ == "__main__":
    main()
