from __future__ import annotations

import hashlib
import json
import argparse
from collections import deque
from itertools import product
from pathlib import Path

from coupled_birth_rank import cones, full_control
from coupled_image_rank import image_domain, necessary_model
from first_image_rank import graph, reverse_machine, path, solve, validate
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def colored_graph(original,b):
    terminals = {s for s in original["terminals"] if s[3] == b}
    reverse = {}
    for s in original["live"]:
        for t,a,c in original["edges"][s]:
            if t in original["live"]:
                reverse.setdefault(t,[]).append(s)
    live,todo = set(terminals),deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(),()):
            if s not in live:
                live.add(s)
                todo.append(s)
    return {**original,"live":live,"terminals":terminals,"empty":original["start"] not in live}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse-basis", action="store_true")
    args = parser.parse_args()
    cone_rows = cones()
    stable,pred,edges = image_domain(cone_rows)
    M = reverse_machine()
    original = {case:graph(*case,M) for case in product(range(2),repeat=3)}
    checkpoint = json.loads((HERE/"first_image_refinement_state.json").read_text())
    saved = json.loads((HERE/"colored_image_rank.json").read_text()) if args.reuse_basis else None
    results = []
    for b in (1,2):
        graphs = {case:colored_graph(g,b) for case,g in original.items()}
        if saved is not None:
            words, cycles = saved["colors"][b-1]["basis"], saved["colors"][b-1]["live_cycles"]
        else:
            words = [c for c in checkpoint["basis"] if c["word"][-1] == b]
            cycles = []
            for c in checkpoint["live_cycles"]:
                g = graphs[c["f"],c["s"] & 1,c["p"] & 1]
                base = tuple(c["base"])
                if base in g["live"]:
                    cycles.append({**c,"suffix":list(path(g,base))})
        model = necessary_model(words,stable,pred,edges,cycles)
        print(json.dumps({"color":b,"words":len(words),"cycles":len(cycles),"variables":len(model.variables),
                          "inequalities":len(model.rows),"graph_counts":[[list(case),len(g["live"]),len(g["terminals"])]
                                                                       for case,g in graphs.items()]}),flush=True)
        answer = solve(model,HERE/f"colored_image_numeric_{b}.json")
        certs,counter = [],None
        if answer["status"] == "exact_feasible":
            for (s,p),r in sorted(edges.items()):
                for f in sorted(pred[s]):
                    cert,word = validate(model,answer["values"],graphs[f,s & 1,p & 1],f,s,p,r)
                    if word is not None:
                        assert word[-1] == b
                        counter = cert
                        break
                    certs.append(cert)
                if counter is not None:
                    break
        data = {"color":b,"status":answer["status"],"basis":words,"live_cycles":cycles,
                "variables":len(model.variables),"inequalities":len(model.rows),"model_sha256":model.digest(),
                "descent_certificates":certs,"counterexample":counter,"producer_all_word_descent":
                    answer["status"] == "exact_feasible" and counter is None}
        if answer["status"] == "exact_feasible":
            data["rank_values"] = [str(x) for x in answer["values"]]
            data["complete_coupled_control"] = None if counter is None else full_control(counter,counter["s"],counter["r"])
        else:
            data.update(bound=answer["bound"],witness=answer["witness"])
        results.append(data)
        print(json.dumps({"color":b,"status":data["status"],"cases":len(certs),"counter":None if counter is None else
                         {k:counter[k] for k in ("f","s","p","difference","bound")}}),flush=True)
    sources = (Path(__file__),HERE/"first_image_rank.py",HERE/"free_origin_image.py",HERE/"coupled_image_rank.py",
               HERE/"coupled_birth_rank.py",HERE/"left_rank.py",HERE/"PREREGISTRATION.md")
    data = {"colors":results,"right_cones":cone_rows,"stable_controls":sorted(stable),
            "predecessor_heads":[[s,sorted(pred[s])] for s in sorted(stable)],
            "all_onset_exclusion_proved":False,"representatives_closed":[],"all_word_rank_proved":False,
            "prefix_edges_are_one_orbit":False,
            "source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    save(HERE/"colored_image_rank.json",data)


if __name__ == "__main__":
    main()
