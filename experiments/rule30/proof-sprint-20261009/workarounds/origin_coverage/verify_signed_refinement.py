from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from pathlib import Path

from verify_coverage import reject
from verify_left_rank import INV
from verify_coupled_universal_rank import check_control
from verify_coupled_image_rank import domain, image_graph, inequality as finite_inequality, keys, transition, scope
from verify_signed_coupled_rank import lower_graph

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def lower_live_proof(stable, pred):
    graphs = {d: lower_graph(d) for d in (0,1)}
    for s in stable:
        g = graphs[s & 1]
        for f in pred[s]:
            reached, todo = {g["starts"][f]}, deque([g["starts"][f]])
            while todo:
                for t,a in g["edges"][todo.popleft()]:
                    if t in g["live"] and t not in reached:
                        reached.add(t)
                        todo.append(t)
            assert reached == g["live"]
    return graphs


def inequality(data, label, cones, stable, pred, graphs, lowers):
    kind, *args = label
    if kind in ("transition", "live_cycle"):
        return finite_inequality(data,label,cones,stable,pred,graphs)
    s, *rest = args
    assert s in stable
    row = Counter()
    if kind.startswith("norm_"):
        q,a = rest
        assert q in range(16) and a in range(3)
        assert kind in ("norm_positive", "norm_negative")
        row["weight",s,q,a] = 1 if kind == "norm_positive" else -1
        row["norm",s,q,a] = -1
        return row,0
    g = lowers[s & 1]
    h = lambda state: ("lower",s,tuple(state))
    if kind == "lower_initial":
        f, = rest
        assert f in pred[s]
        row[h(g["starts"][f])] += 1
        row["offset",s] -= 1
        for q,a in g["prefixes"][f]:
            row["weight",s,q,a] -= 1
    elif kind == "lower_terminal":
        state, = rest
        assert tuple(state) in g["terminals"]
        row[h(state)] -= 1
    else:
        assert kind == "lower_edge"
        state,a,target = rest
        state,target = tuple(state),tuple(target)
        assert state in g["live"] and target in g["live"] and (target,a) in g["edges"][state]
        row[h(target)] += 1
        row[h(state)] -= 1
        row["weight",s,state[0],a] -= 1
    return row,0


def farkas(data,cones,stable,pred,graphs,lowers):
    assert data["status"] == "exact_infeasible"
    total,bound,kinds = Counter(),Fraction(0),Counter()
    for item in data["witness"]:
        weight = Fraction(item["weight"])
        assert weight > 0
        row,rhs = inequality(data,item["label"],cones,stable,pred,graphs,lowers)
        for key,a in row.items():
            total[key] += weight*a
        bound += weight*rhs
        kinds[item["label"][0]] += 1
    assert all(v == 0 for v in total.values()) and bound == Fraction(data["bound"]) < 0
    return {"rows":len(data["witness"]),"bound":str(bound),"row_types":dict(kinds)}


def countercontrols(data,stable,pred,cones):
    for c in data["refinements"]:
        f,s,p,r = [c[k] for k in ("f","s","p","r")]
        assert f in pred[s] and cones[s,r] == p
        x = dict(zip(keys(stable),map(Fraction,c["candidate_rank_values"])))
        assert len(x) == len(c["candidate_rank_values"]) == 49*len(stable)
        row,b = transition(c,s,p)
        assert sum(x[key]*a for key,a in row.items()) == Fraction(c["difference"]) > b == c["bound"]
        check_control(c["complete_coupled_control"])


def main():
    data = json.loads((HERE/"signed_refinement.json").read_text())
    for name,digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    scope(data)
    cones,stable,pred,edges = domain(data)
    graphs = {(f,d,e):image_graph(f,d,e) for f in (0,1) for d in (0,1) for e in (0,1)}
    lowers = lower_live_proof(stable,pred)
    result = farkas(data,cones,stable,pred,graphs,lowers)
    countercontrols(data,stable,pred,cones)
    for case in data["complete_coupled_controls"]:
        check_control(case)
    negatives = []
    def bad_case(name,bad,check):
        reject(check,bad)
        negatives.append(name)
    check = lambda d:farkas(d,cones,stable,pred,graphs,lowers)
    bad = copy.deepcopy(data)
    bad["witness"][0]["weight"] = str(2*Fraction(bad["witness"][0]["weight"]))
    bad_case("rational signed-rank multiplier altered",bad,check)
    bad = copy.deepcopy(data)
    bad["bound"] = "0"
    bad_case("negative signed-rank contradiction erased",bad,check)
    bad = copy.deepcopy(data)
    item = next(x for x in bad["witness"] if x["label"][0] == "lower_edge")
    item["label"][-1][0] ^= 1
    bad_case("lower-bound bit-action edge altered",bad,check)
    bad = copy.deepcopy(data)
    bad["witness"].append({"row":-1,"weight":"1","label":["lower_initial",min(stable),2]})
    bad_case("illegal lower-bound predecessor head",bad,check)
    bad = copy.deepcopy(data)
    bad["refinements"][0]["difference"] = "0"
    bad_case("signed candidate countervalue erased",bad,lambda d:countercontrols(d,stable,pred,cones))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("signed-template refutation promoted to singleton exclusion",bad,scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("independent signed-rank cones spliced into one orbit",bad,scope)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("complete signed-rank legal tail discarded",bad,check_control)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["full_rows_hex"][2] = "0x0"
    bad_case("signed-rank full original-rule row altered",bad,check_control)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["infinite_center_compatibility"] = True
    bad_case("finite signed-rank witness promoted to infinite compatibility",bad,check_control)
    sources = (Path(__file__),HERE/"verify_signed_coupled_rank.py",HERE/"verify_coupled_image_rank.py",
               HERE/"verify_coupled_universal_rank.py",HERE/"verify_left_rank.py",HERE/"verify_coverage.py",
               HERE/"RESULTS.md",HERE/"PREREGISTRATION.md")
    receipt = {"verified":True,"signed_template_refuted_on_L0_one_guard_lower_bound_domain":True,
               "exact_farkas":result,"candidate_counterexamples":len(data["refinements"]),
               "complete_coupled_controls":len(data["complete_coupled_controls"]),
               "all_onset_exclusion_proved":False,"representatives_closed":[],
               "negative_controls_rejected":len(negatives),"negative_controls":negatives,
               "source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256":{"signed_refinement.json":hashlib.sha256((HERE/"signed_refinement.json").read_bytes()).hexdigest()}}
    (HERE/"signed_refinement_verification.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({k:receipt[k] for k in ("verified","exact_farkas","candidate_counterexamples",
                                          "complete_coupled_controls","negative_controls_rejected")}))


if __name__ == "__main__":
    main()
