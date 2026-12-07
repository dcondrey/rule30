from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path

from colored_image_rank import colored_graph
from colored_graph_refinement import add_graph
from coupled_birth_rank import cones, full_control
from coupled_image_rank import image_domain, necessary_model
from first_image_rank import graph, solve, validate
from second_origin_image import machine, member, START, FINAL
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def reverse_machine():
    language = machine()
    states = sorted(language)
    indices = {s: i for i, s in enumerate(states)}
    edges = [[] for _ in states]
    for s in states:
        for a, _, _, t in language[s]:
            edges[indices[t]].append((a, indices[s]))
    return {"states": states, "edges": edges, "initial": indices[FINAL], "terminal": indices[START]}


def main():
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    original = machine()
    M = reverse_machine()
    base = {case: graph(*case, M) for case in product(range(2), repeat=3)}
    seed = json.loads((HERE / "first_image_refinement.json").read_text())["basis"]
    results = []
    for b in (1, 2):
        graphs = {case: colored_graph(g, b) for case, g in base.items()}
        state_path = HERE / f"second_image_rank_state_{b}.json"
        if state_path.exists():
            saved = json.loads(state_path.read_text())
            words, cases, history = [saved[k] for k in ("basis", "complete_cases", "refinements")]
        else:
            words = [c for c in seed if c["word"][-1] == b and member(original, tuple(reversed(c["word"])))]
            cases, history = [], []
        while True:
            model = necessary_model(words, stable, pred, edges)
            for f, s, p in cases:
                add_graph(model, graphs[f, s & 1, p & 1], f, s, p)
            save(state_path, {"color": b, "basis": words, "live_cycles": [], "complete_cases": cases,
                              "refinements": history, "model_sha256": model.digest()})
            print(json.dumps({"color": b, "words": len(words), "complete_cases": len(cases),
                              "variables": len(model.variables), "inequalities": len(model.rows)}), flush=True)
            answer = solve(model, HERE / f"second_image_numeric_{b}_{len(cases)}.json")
            certs, counter = [], None
            if answer["status"] == "exact_infeasible":
                break
            for (s, p), r in sorted(edges.items()):
                for f in sorted(pred[s]):
                    cert, word = validate(model, answer["values"], graphs[f, s & 1, p & 1], f, s, p, r)
                    if word is not None:
                        assert word[-1] == b and member(original, tuple(reversed(word)))
                        counter = cert
                        break
                    certs.append(cert)
                if counter is not None:
                    break
            if counter is None:
                break
            case = [counter[k] for k in ("f", "s", "p")]
            assert case not in cases
            history.append({**counter, "candidate_rank_values": [str(x) for x in answer["values"][:49 * len(stable)]],
                            "complete_coupled_control": full_control(counter, counter["s"], counter["r"])})
            cases.append(case)
            print(json.dumps({"color": b, "new_complete_case": case, "difference": counter["difference"],
                              "bound": counter["bound"]}), flush=True)
        result = {"color": b, "status": answer["status"], "basis": words, "live_cycles": [], "complete_cases": cases,
                  "refinements": history, "variables": len(model.variables), "inequalities": len(model.rows),
                  "model_sha256": model.digest(), "producer_all_word_descent": answer["status"] == "exact_feasible",
                  "graph_counts": [[list(case), len(g["live"]),
                                    sum(t in g["live"] for s in g["live"] for t, a, c in g["edges"][s]),
                                    len(g["terminals"])] for case, g in graphs.items()]}
        if answer["status"] == "exact_infeasible":
            result.update(bound=answer["bound"], witness=answer["witness"])
            controls = {(x["label"][1], x["label"][3], x["label"][5]) for x in answer["witness"]
                        if x["label"][0] == "transition"}
            result["complete_coupled_controls"] = [full_control(words[i], s, r) for i, s, r in sorted(controls)]
        else:
            result.update(rank_values=[str(x) for x in answer["values"][:49 * len(stable)]], descent_certificates=certs)
        results.append(result)
        save(HERE / f"second_image_result_{b}.json", result)
        print(json.dumps({"color": b, "status": result["status"], "bound": result.get("bound")}), flush=True)
    sources = (Path(__file__), HERE / "second_origin_image.py", HERE / "colored_image_rank.py", HERE / "colored_graph_refinement.py",
               HERE / "first_image_rank.py", HERE / "free_origin_image.py", HERE / "coupled_image_rank.py",
               HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data = {"colors": results, "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)], "domain": "L2 with invariant deep color and mandatory P_f",
            "all_onset_exclusion_proved": False, "representatives_closed": [], "all_word_rank_proved": False,
            "prefix_edges_are_one_orbit": False,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    save(HERE / "second_image_rank.json", data)


if __name__ == "__main__":
    main()
