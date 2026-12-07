from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path

from coupled_birth_rank import cones, full_control
from coupled_image_rank import image_domain, necessary_model
from first_image_rank import graph, reverse_machine, validate, solve
from coupled_universal_rank import exact_certificate
from free_origin_image import machine, member
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def add(words,cycles,history,counter,values,control):
    assert counter["word"] not in [c["word"] for c in words]
    assert member(machine(),tuple(reversed(counter["word"])))
    words.append({k:counter[k] for k in ("word","following","branches")})
    if counter["live_cycle"] is not None:
        cycles.append(counter["live_cycle"])
    history.append({**counter,"candidate_rank_values":[str(x) for x in values],"complete_coupled_control":control})


def main():
    cone_rows = cones()
    stable,pred,edges = image_domain(cone_rows)
    M = reverse_machine()
    graphs = {case:graph(*case,M) for case in product(range(2),repeat=3)}
    state_path = HERE/"first_image_refinement_state.json"
    if state_path.exists():
        state = json.loads(state_path.read_text())
        words,cycles,history = state["basis"],state["live_cycles"],state["refinements"]
        assert necessary_model(words,stable,pred,edges,cycles).digest() == state["model_sha256"]
    else:
        seed = json.loads((HERE/"first_image_rank.json").read_text())
        words,cycles,history = seed["basis"],[],[]
        add(words,cycles,history,seed["counterexample"],seed["rank_values"],seed["complete_coupled_controls"][0])
    while True:
        model = necessary_model(words,stable,pred,edges,cycles)
        save(state_path,{"basis":words,"live_cycles":cycles,"refinements":history,"model_sha256":model.digest()})
        print(json.dumps({"refinement":len(history),"variables":len(model.variables),"inequalities":len(model.rows),
                          "words":len(words),"first_image_cycles":len(cycles)}),flush=True)
        saved_path = HERE/"first_image_refinement.json"
        saved = json.loads(saved_path.read_text()) if saved_path.exists() else {}
        if saved.get("status") == "exact_infeasible" and saved.get("model_sha256") == model.digest():
            support = [(x["row"], Fraction(x["weight"])) for x in saved["witness"]]
            assert all(x["label"] == list(model.labels[x["row"]]) for x in saved["witness"])
            assert str(exact_certificate(model,support)) == saved["bound"]
            answer = {k:saved[k] for k in ("status","witness","bound")}
        else:
            answer = solve(model,HERE/f"first_image_refinement_numeric_{len(history)}.json")
        certs,counter = [],None
        if answer["status"] == "exact_infeasible":
            break
        values = answer["values"]
        for (s,p),r in sorted(edges.items()):
            for f in sorted(pred[s]):
                cert,word = validate(model,values,graphs[f,s&1,p&1],f,s,p,r)
                if word is not None:
                    counter = cert
                    break
                certs.append(cert)
            if counter is not None:
                break
        if counter is None:
            break
        print(json.dumps({"f":counter["f"],"edge":[counter["s"],counter["p"]],"length":len(counter["word"]),
                          "gain":counter["difference"],"bound":counter["bound"]}),flush=True)
        add(words,cycles,history,counter,values,full_control(counter,counter["s"],counter["r"]))
    data = {"status":answer["status"],"basis":words,"live_cycles":cycles,"refinements":history,
            "right_cones":cone_rows,"stable_controls":sorted(stable),"predecessor_heads":[[s,sorted(pred[s])] for s in sorted(stable)],
            "variables":len(model.variables),"inequalities":len(model.rows),"model_sha256":model.digest(),
            "domain":"normalized first free-origin image L1 with mandatory P_f",
            "graph_counts":[[list(case),len(g["live"]),sum(t in g["live"] for s in g["live"] for t,a,b in g["edges"][s]),
                              len(g["terminals"])] for case,g in graphs.items()],
            "all_word_rank_proved":False,"all_onset_exclusion_proved":False,"representatives_closed":[],
            "prefix_edges_are_one_orbit":False}
    if answer["status"] == "exact_infeasible":
        data.update(bound=answer["bound"],witness=answer["witness"])
        controls = {(x["label"][1],x["label"][3],x["label"][5]) for x in answer["witness"] if x["label"][0] == "transition"}
        data["complete_coupled_controls"] = [full_control(words[i],s,r) for i,s,r in sorted(controls)]
    else:
        data.update(rank_values=[str(x) for x in values],descent_certificates=certs,producer_all_word_descent=True)
    sources = (Path(__file__),HERE/"first_image_rank.py",HERE/"free_origin_image.py",HERE/"coupled_image_rank.py",
               HERE/"coupled_birth_rank.py",HERE/"left_rank.py",HERE/"PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE/"first_image_refinement.json",data)
    print(json.dumps({"status":data["status"],"refinements":len(history),"bound":data.get("bound")}),flush=True)


if __name__ == "__main__":
    main()
