from __future__ import annotations

import hashlib
import json
import argparse
from collections import Counter, deque
from fractions import Fraction
from pathlib import Path

from coupled_birth_rank import cones
from coupled_image_rank import image_domain, necessary_model
from finite_bridge import block
from first_image_rank import graph
from front_rank_refinement import validate
from front_word_rank import recognizer, front_graph
from left_rank import PREFIXES, generator_action
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard import evaluate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def augment(base, f, d, e, g):
    q3 = 15 * g
    for a in PREFIXES[e]:
        q3, _ = generator_action(a, q3, 4)
    q2 = 15 * e
    for a in PREFIXES[d]:
        q2, c = generator_action(a, q2, 4)
        q3, _ = generator_action(c, q3, 4)
    q1 = 15 * d
    for a in PREFIXES[f]:
        q1, b = generator_action(a, q1, 4)
        q2, c = generator_action(b, q2, 4)
        q3, _ = generator_action(c, q3, 4)
    assert (q1, q2) == base["start"][:2]
    start = base["start"] + (q3,)
    reached, todo, edges, reverse = {start}, deque([start]), {}, {}
    while todo:
        source = todo.popleft()
        outgoing = []
        for target, a, b in base["edges"][source[:-1]]:
            if target not in base["live"]:
                continue
            _, c = generator_action(b, source[1], 4)
            carry, _ = generator_action(c, source[-1], 4)
            target = target + (carry,)
            outgoing.append((target, a, b))
            reverse.setdefault(target, []).append(source)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[source] = outgoing
    terminals = {s for s in reached if s[:-1] in base["terminals"] and s[-1] == 0}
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
    parser.add_argument("--compact-existing", action="store_true")
    args = parser.parse_args()
    if args.compact_existing:
        path = HERE / "third_guard_rank.json"
        raw = path.read_bytes()
        receipt = json.loads((HERE / "third_guard_rank_verification.json").read_text())
        assert receipt["verified"] and receipt["artifact_sha256"][path.name] == hashlib.sha256(raw).hexdigest()
        data = json.loads(raw)
        for result in data["results"]:
            for trial in result["trials"]:
                for cert in trial["descent_certificates"]:
                    compact(cert)
        data["source_sha256"][str(Path(__file__).relative_to(ROOT))] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        save(path, data)
        print(json.dumps({"exact_potential_encoding_compacted": True}), flush=True)
        return
    cone_rows = cones()
    stable, pred, controls = image_domain(cone_rows)
    model = necessary_model([], stable, pred, controls)
    M = reverse_machine()
    results = []
    for residue in (1, 3):
        D = recognizer(residue)
        bases, graphs = {}, {}
        trials = []
        for name in ("signed_second_image.json", "potential_face_candidate_4.json"):
            point = json.loads((HERE / name).read_text())
            named = {tuple(k): Fraction(v) for k, v in point["primal_values"] if k[0] in ("weight", "offset")}
            values = [named[key] for key in model.variables]
            certs, counter, control = [], None, None
            for (s, p), r in sorted(controls.items()):
                third = block(p & 31) & 1
                for f in sorted(pred[s]):
                    case = (f, s & 1, p & 1, third)
                    if case not in graphs:
                        prefix = case[:3]
                        if prefix not in bases:
                            bases[prefix] = front_graph(graph(*prefix, M), D, f)
                        graphs[case] = augment(bases[prefix], *case)
                        g = graphs[case]
                        print(json.dumps({"residue": residue, "case": case, "live": len(g["live"]), "terminals": len(g["terminals"])}), flush=True)
                    cert, word = validate(model, values, graphs[case], f, s, p, r)
                    if word is not None:
                        control = evaluate(list(word), s + 128 * r)
                        assert control["third_guard_accepted"] and control["next_seven_control"] == p
                        counter = cert
                        break
                    certs.append(cert)
                if counter is not None:
                    break
            trial = {"artifact": name, "all_word_descent_proved": counter is None,
                     "descent_certificates": certs, "counterexample": counter,
                     "complete_three_guard_control": control}
            for cert in certs:
                compact(cert)
            trials.append(trial)
            print(json.dumps({"residue": residue, "artifact": name, "cases": len(certs),
                              "counter": None if counter is None else {k: counter[k] for k in ("f", "s", "p", "difference", "bound", "word")}}), flush=True)
        counts = [[list(case), len(g["live"]), sum(t in g["live"] for s in g["live"] for t, a, b in g["edges"][s]), len(g["terminals"])] for case, g in sorted(graphs.items())]
        results.append({"residue": residue, "trials": trials, "graph_counts": counts})
        save(HERE / f"third_guard_rank_result_{residue}.json", results[-1])
    sources = (Path(__file__), HERE / "third_guard.py", HERE / "front_rank_refinement.py", HERE / "front_word_rank.py",
               HERE / "second_image_rank.py", HERE / "first_image_rank.py", HERE / "left_rank.py", HERE / "finite_bridge.py",
               HERE / "THREE_GUARD_PREREGISTRATION.md")
    data = {"results": results, "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "all_word_rank_proved": False, "prefix_edges_are_one_orbit": False,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in ("signed_second_image.json", "potential_face_candidate_4.json", "moving_front.json")}}
    save(HERE / "third_guard_rank.json", data)


def compact(cert):
    if "potential" not in cert:
        return
    pairs = cert.pop("potential")
    default = Counter(v for s, v in pairs).most_common(1)[0][0]
    exceptions = [(s, v) for s, v in pairs if v != default]
    reconstructed = {tuple(s): default for s, _ in pairs}
    reconstructed.update((tuple(s), v) for s, v in exceptions)
    assert len(reconstructed) == len(pairs) and all(reconstructed[tuple(s)] == v for s, v in pairs)
    cert.update(potential_default=default, potential_exceptions=exceptions)


if __name__ == "__main__":
    main()
