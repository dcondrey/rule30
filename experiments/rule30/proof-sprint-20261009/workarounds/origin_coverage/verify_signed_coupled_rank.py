from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from fractions import Fraction
from pathlib import Path

from verify_coverage import reject
from verify_left_rank import INV, BAD, PREFIXES
from verify_coupled_universal_rank import check_control
from verify_coupled_image_rank import domain, keys, transition, image_graph, cycle_row, scope

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def lower_graph(d):
    starts, prefixes = {}, {}
    for f in (0, 1):
        q, prefix = 15*d, []
        for a in PREFIXES[f]:
            prefix.append((q, a))
            q, _ = INV[a, q]
        starts[f], prefixes[f] = (q, *PREFIXES[f][-2:]), prefix
    reached, todo, edges, reverse = set(starts.values()), deque(starts.values()), {}, {}
    while todo:
        state = todo.popleft()
        outgoing = []
        for a in range(3):
            if state[1:]+(a,) in BAD or state[2] in (0, 1) and a == 1:
                continue
            q, _ = INV[a, state[0]]
            target = (q, state[2], a)
            outgoing.append((target, a))
            reverse.setdefault(target, []).append(state)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[state] = outgoing
    terminals = {s for s in reached if s[0] == 0 and s[2] in (1, 2) and s[1:]+(0,) not in BAD}
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    assert set(starts.values()) <= live
    return {"starts": starts, "prefixes": prefixes, "edges": edges, "live": live, "terminals": terminals}


def lower_bounds(data, stable, pred):
    x = dict(zip(keys(stable), map(Fraction, data["rank_values"])))
    assert len(x) == len(data["rank_values"]) == 49*len(stable)
    assert sum(v < 0 for key,v in x.items() if key[0] == "weight") == data["negative_rank_weights"]
    assert data["lower_bound"] == "0"
    certs = data["lower_certificates"]
    assert len(certs) == len(stable) and {c["s"] for c in certs} == stable
    graphs = {d: lower_graph(d) for d in (0, 1)}
    for c in certs:
        s, g = c["s"], graphs[c["s"] & 1]
        hs = {tuple(t):Fraction(h) for t,h in c["potential"]}
        assert len(hs) == len(c["potential"]) and set(hs) == g["live"]
        for f in pred[s]:
            initial = x["offset",s]+sum(x["weight",s,q,a] for q,a in g["prefixes"][f])
            assert hs[g["starts"][f]] <= initial
        for source in g["live"]:
            for target,a in g["edges"][source]:
                if target in g["live"]:
                    assert hs[target] <= hs[source]+x["weight",s,source[0],a]
        assert all(hs[t] >= 0 for t in g["terminals"])
    return x, graphs


def candidate(data, cones, stable, pred, edges):
    x, lowers = lower_bounds(data,stable,pred)
    graphs = {(f,d,e):image_graph(f,d,e) for f in (0,1) for d in (0,1) for e in (0,1)}
    finite = 0
    for c in data["basis"]:
        f = PREFIXES.index(tuple(c["word"][:4]))
        for s,p in edges:
            if f in pred[s] and c["branches"] == [s&1,p&1]:
                row,b = transition(c,s,p)
                assert sum(x[key]*a for key,a in row.items()) <= b
                finite += 1
    for c in data["live_cycles"]:
        row,b = cycle_row(c,cones,pred,graphs)
        assert sum(x[key]*a for key,a in row.items()) <= b
    counter = data["counterexample"]
    assert counter is not None and data["status"] == "exact_finite_candidate"
    f,s,p,r = [counter[k] for k in ("f","s","p","r")]
    assert f in pred[s] and cones[s,r] == p and tuple(counter["word"][:4]) == PREFIXES[f]
    row,b = transition(counter,s,p)
    delta = sum(x[key]*a for key,a in row.items())
    assert delta == Fraction(counter["difference"]) > b == counter["bound"]
    if counter["live_cycle"] is not None:
        cycle_row(counter["live_cycle"],cones,pred,graphs)
    assert len(data["complete_coupled_controls"]) == 1
    check_control(data["complete_coupled_controls"][0])
    control = data["complete_coupled_controls"][0]
    assert control["word"] == counter["word"] and control["s"] == s and control["r"] == r
    return {"universal_lower_bound_proved":True,"lower_graph_states":44*112,
            "lower_graph_edges":44*256,"signed_weights":data["negative_rank_weights"],
            "finite_descent_inequalities":finite,"live_cycle_inequalities":len(data["live_cycles"]),
            "counterword_length":len(counter["word"]),"counterword_gain":str(delta)}


def main():
    data = json.loads((HERE/"signed_coupled_rank.json").read_text())
    for name,digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    scope(data)
    cones,stable,pred,edges = domain(data)
    result = candidate(data,cones,stable,pred,edges)
    negatives = []
    def bad_case(name,bad,check):
        reject(check,bad)
        negatives.append(name)
    bad = copy.deepcopy(data)
    bad["lower_certificates"][0]["potential"].pop()
    bad_case("missing lower-bound live state",bad,lambda d:lower_bounds(d,stable,pred))
    bad = copy.deepcopy(data)
    g = lower_graph(bad["lower_certificates"][0]["s"]&1)
    t = next(iter(g["terminals"]))
    for item in bad["lower_certificates"][0]["potential"]:
        if tuple(item[0]) == t:
            item[1] = "-1"
    bad_case("negative lower-bound terminal",bad,lambda d:lower_bounds(d,stable,pred))
    bad = copy.deepcopy(data)
    bad["lower_bound"] = "1"
    bad_case("unsupported stronger lower bound",bad,lambda d:lower_bounds(d,stable,pred))
    bad = copy.deepcopy(data)
    bad["negative_rank_weights"] = 0
    bad_case("negative coefficients silently discarded",bad,lambda d:lower_bounds(d,stable,pred))
    bad = copy.deepcopy(data)
    bad["counterexample"]["difference"] = "0"
    bad_case("accepting rank gain erased",bad,lambda d:candidate(d,cones,stable,pred,edges))
    bad = copy.deepcopy(data)
    bad["all_word_rank_proved"] = True
    bad_case("finite descent promoted to universal descent",bad,scope)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("complete evolving legal tail discarded",bad,check_control)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["singleton_origin"] = True
    bad_case("finite coupled control relabelled as singleton",bad,check_control)
    sources = (Path(__file__),HERE/"verify_coupled_image_rank.py",HERE/"verify_coupled_universal_rank.py",
               HERE/"verify_left_rank.py",HERE/"verify_coverage.py",HERE/"RESULTS.md",HERE/"PREREGISTRATION.md")
    receipt = {"verified":True,"validation":result,"all_onset_exclusion_proved":False,"representatives_closed":[],
               "negative_controls_rejected":len(negatives),"negative_controls":negatives,
               "source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256":{"signed_coupled_rank.json":hashlib.sha256((HERE/"signed_coupled_rank.json").read_bytes()).hexdigest()}}
    (HERE/"signed_coupled_rank_verification.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps({"verified":True,"validation":result,"negative_controls_rejected":len(negatives)}))


if __name__ == "__main__":
    main()
