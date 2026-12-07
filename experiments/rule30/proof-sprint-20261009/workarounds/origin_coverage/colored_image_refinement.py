from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path

from colored_image_rank import colored_graph
from coupled_birth_rank import cones, full_control
from coupled_image_rank import image_domain, necessary_model
from first_image_rank import graph, reverse_machine, solve, validate
from first_image_refinement import add
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    M = reverse_machine()
    original = {case: graph(*case, M) for case in product(range(2), repeat=3)}
    probes = json.loads((HERE / "colored_image_rank.json").read_text())["colors"]
    results = []
    for b in (1, 2):
        graphs = {case: colored_graph(g, b) for case, g in original.items()}
        state_path = HERE / f"colored_image_refinement_state_{b}.json"
        if state_path.exists():
            state = json.loads(state_path.read_text())
            words, cycles, history = state["basis"], state["live_cycles"], state["refinements"]
            assert necessary_model(words, stable, pred, edges, cycles).digest() == state["model_sha256"]
        else:
            probe = probes[b - 1]
            assert probe["color"] == b and probe["status"] == "exact_feasible"
            words, cycles, history = probe["basis"], probe["live_cycles"], []
            counter = probe["counterexample"]
            add(words, cycles, history, counter, probe["rank_values"], full_control(counter, counter["s"], counter["r"]))
        while True:
            assert all(c["word"][-1] == b for c in words)
            model = necessary_model(words, stable, pred, edges, cycles)
            save(state_path, {"color": b, "basis": words, "live_cycles": cycles, "refinements": history,
                              "model_sha256": model.digest()})
            print(json.dumps({"color": b, "refinement": len(history), "words": len(words),
                              "cycles": len(cycles), "inequalities": len(model.rows)}), flush=True)
            answer = solve(model, HERE / f"colored_refinement_numeric_{b}_{len(history)}.json")
            certs, counter = [], None
            if answer["status"] == "exact_infeasible":
                break
            for (s, p), r in sorted(edges.items()):
                for f in sorted(pred[s]):
                    cert, word = validate(model, answer["values"], graphs[f, s & 1, p & 1], f, s, p, r)
                    if word is not None:
                        assert word[-1] == b
                        counter = cert
                        break
                    certs.append(cert)
                if counter is not None:
                    break
            if counter is None:
                break
            print(json.dumps({"color": b, "edge": [counter["s"], counter["p"]], "f": counter["f"],
                              "length": len(counter["word"]), "difference": counter["difference"],
                              "bound": counter["bound"]}), flush=True)
            add(words, cycles, history, counter, answer["values"], full_control(counter, counter["s"], counter["r"]))
        result = {"color": b, "status": answer["status"], "basis": words, "live_cycles": cycles,
                  "refinements": history, "variables": len(model.variables), "inequalities": len(model.rows),
                  "model_sha256": model.digest(), "producer_all_word_descent": answer["status"] == "exact_feasible",
                  "graph_counts": [[list(case), len(g["live"]), len(g["terminals"])] for case, g in graphs.items()]}
        if answer["status"] == "exact_infeasible":
            result.update(bound=answer["bound"], witness=answer["witness"])
            controls = {(x["label"][1], x["label"][3], x["label"][5]) for x in answer["witness"]
                        if x["label"][0] == "transition"}
            result["complete_coupled_controls"] = [full_control(words[i], s, r) for i, s, r in sorted(controls)]
        else:
            result.update(rank_values=[str(x) for x in answer["values"]], descent_certificates=certs)
        results.append(result)
        save(HERE / f"colored_image_result_{b}.json", result)
        print(json.dumps({"color": b, "status": result["status"], "refinements": len(history),
                          "bound": result.get("bound")}), flush=True)
    sources = (Path(__file__), HERE / "colored_image_rank.py", HERE / "first_image_rank.py",
               HERE / "first_image_refinement.py", HERE / "free_origin_image.py", HERE / "coupled_image_rank.py",
               HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data = {"colors": results, "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "all_onset_exclusion_proved": False, "representatives_closed": [], "all_word_rank_proved": False,
            "prefix_edges_are_one_orbit": False,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    save(HERE / "colored_image_refinement.json", data)


if __name__ == "__main__":
    main()
