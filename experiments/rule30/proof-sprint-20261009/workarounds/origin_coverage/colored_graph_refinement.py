from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from colored_image_rank import colored_graph
from coupled_birth_rank import cones, full_control
from coupled_image_rank import image_domain, necessary_model
from coupled_universal_rank import exact_certificate
from first_image_rank import graph, reverse_machine, solve, validate
from left_rank import PREFIXES, generator_action
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def add_graph(model, g, f, s, p):
    h = lambda state: ("image_potential", f, s, p, tuple(state))
    for state in sorted(g["live"]):
        model.var(h(state))
    terms = [(("offset", p), 1), (("offset", s), -1), (h(g["start"]), -1)]
    q = 15 * (p & 1)
    for a in PREFIXES[s & 1]:
        terms.append((("weight", p, q, a), 1))
        q, _ = generator_action(a, q, 4)
    for source, a, target, b in g["prefix_edges"]:
        terms += [(("weight", p, source[1], b), 1), (("weight", s, source[0], a), -1)]
    model.row(terms, 0, ("graph_initial", f, s, p))
    for source in sorted(g["live"]):
        for target, a, b in g["edges"][source]:
            if target in g["live"]:
                model.row([(h(source), 1), (h(target), -1), (("weight", p, source[1], b), 1),
                           (("weight", s, source[0], a), -1)], 0,
                          ("graph_edge", f, s, p, source, a, target, b))
    for state in sorted(g["terminals"]):
        model.row([(h(state), 1), (("weight", p, 0, 0), -2)],
                  -int(s & 1 == 0 and p & 1 == 1), ("graph_terminal", f, s, p, state))


def main():
    cone_rows = cones()
    stable, pred, edges = image_domain(cone_rows)
    M = reverse_machine()
    base = {case: graph(*case, M) for case in product(range(2), repeat=3)}
    probes = json.loads((HERE / "colored_image_rank.json").read_text())["colors"]
    results = []
    for b in (1, 2):
        graphs = {case: colored_graph(g, b) for case, g in base.items()}
        state_path = HERE / f"colored_graph_state_{b}.json"
        if state_path.exists():
            checkpoint = json.loads(state_path.read_text())
            words, cycles, cases, history = [checkpoint[k] for k in ("basis", "live_cycles", "complete_cases", "refinements")]
        else:
            cycle_path = HERE / f"colored_image_refinement_state_{b}.json"
            checkpoint = json.loads(cycle_path.read_text()) if cycle_path.exists() else probes[b - 1]
            words, cycles = checkpoint["basis"], checkpoint["live_cycles"]
            cases, history = [], []
        while True:
            model = necessary_model(words, stable, pred, edges, cycles)
            for f, s, p in cases:
                add_graph(model, graphs[f, s & 1, p & 1], f, s, p)
            save(state_path, {"color": b, "basis": words, "live_cycles": cycles, "complete_cases": cases,
                              "refinements": history, "model_sha256": model.digest()})
            print(json.dumps({"color": b, "complete_cases": len(cases), "variables": len(model.variables),
                              "inequalities": len(model.rows)}), flush=True)
            saved_path = HERE / f"colored_graph_result_{b}.json"
            saved = json.loads(saved_path.read_text()) if saved_path.exists() else {}
            if saved.get("status") == "exact_infeasible" and saved.get("model_sha256") == model.digest():
                support = [(x["row"], Fraction(x["weight"])) for x in saved["witness"]]
                assert all(json.loads(json.dumps(model.labels[x["row"]])) == x["label"] for x in saved["witness"])
                assert str(exact_certificate(model, support)) == saved["bound"]
                answer = {k: saved[k] for k in ("status", "witness", "bound")}
            else:
                answer = solve(model, HERE / f"colored_graph_numeric_{b}_{len(cases)}.json")
            certs, counter = [], None
            if answer["status"] == "exact_infeasible":
                break
            for (s, p), r in sorted(edges.items()):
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
            case = [counter[k] for k in ("f", "s", "p")]
            assert case not in cases
            history.append({**counter, "candidate_rank_values": [str(x) for x in answer["values"][:49 * len(stable)]],
                            "complete_coupled_control": full_control(counter, counter["s"], counter["r"])})
            cases.append(case)
            print(json.dumps({"color": b, "new_complete_case": case, "difference": counter["difference"],
                              "bound": counter["bound"]}), flush=True)
        result = {"color": b, "status": answer["status"], "basis": words, "live_cycles": cycles,
                  "complete_cases": cases, "refinements": history, "variables": len(model.variables),
                  "inequalities": len(model.rows), "model_sha256": model.digest(),
                  "producer_all_word_descent": answer["status"] == "exact_feasible"}
        if answer["status"] == "exact_infeasible":
            result.update(bound=answer["bound"], witness=answer["witness"])
            controls = {(x["label"][1], x["label"][3], x["label"][5]) for x in answer["witness"]
                        if x["label"][0] == "transition"}
            result["complete_coupled_controls"] = [full_control(words[i], s, r) for i, s, r in sorted(controls)]
        else:
            result.update(rank_values=[str(x) for x in answer["values"][:49 * len(stable)]], descent_certificates=certs)
        results.append(result)
        save(HERE / f"colored_graph_result_{b}.json", result)
        print(json.dumps({"color": b, "status": result["status"], "bound": result.get("bound")}), flush=True)
    sources = (Path(__file__), HERE / "colored_image_rank.py", HERE / "first_image_rank.py", HERE / "free_origin_image.py",
               HERE / "coupled_image_rank.py", HERE / "coupled_birth_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    data = {"colors": results, "right_cones": cone_rows, "stable_controls": sorted(stable),
            "predecessor_heads": [[s, sorted(pred[s])] for s in sorted(stable)],
            "all_onset_exclusion_proved": False, "representatives_closed": [], "all_word_rank_proved": False,
            "prefix_edges_are_one_orbit": False,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    save(HERE / "colored_graph_refinement.json", data)


if __name__ == "__main__":
    main()
