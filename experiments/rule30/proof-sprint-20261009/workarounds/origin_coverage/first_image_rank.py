from __future__ import annotations

import hashlib
import json
from collections import deque
from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, vstack

from coupled_birth_rank import cones, exact_feasible, full_control, rank_value
from coupled_image_rank import image_domain, image_graph, necessary_model
from coupled_universal_rank import exact_certificate, recover_dual
from free_origin_image import machine, member, START, FINAL
from signed_coupled_rank import recover
from left_rank import PREFIXES, dual, phi, generator_action

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def reverse_machine():
    original = machine()
    states = sorted(original)
    ids = {s:i for i,s in enumerate(states)}
    edges = [[] for _ in states]
    for source in states:
        for b,a,c,target in original[source]:
            edges[ids[target]].append((b,ids[source]))
    return {"states":states,"edges":edges,"initial":ids[FINAL],"terminal":ids[START]}


def closure(M,mask):
    todo = deque(i for i in range(len(M["states"])) if mask >> i & 1)
    while todo:
        for a,t in M["edges"][todo.popleft()]:
            if a == -1 and not mask >> t & 1:
                mask |= 1 << t
                todo.append(t)
    return mask


def advance(M,mask,a):
    target = 0
    for i in range(len(M["states"])):
        if mask >> i & 1:
            for b,t in M["edges"][i]:
                if b == a:
                    target |= 1 << t
    return closure(M,target)


def graph(f,d,e,M):
    base = image_graph(f,d,e)
    mask = closure(M,1 << M["initial"])
    for a in PREFIXES[f]:
        mask = advance(M,mask,a)
    start = base["start"]+(mask,)
    reached,todo,edges,reverse = {start},deque([start]),{},{}
    while todo:
        source = todo.popleft()
        outgoing = []
        for t,a,b in base["edges"][source[:4]]:
            if t not in base["live"]:
                continue
            mask = advance(M,source[4],a)
            if not mask:
                continue
            target = t+(mask,)
            outgoing.append((target,a,b))
            reverse.setdefault(target,[]).append(source)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[source] = outgoing
    terminals = {s for s in reached if s[:4] in base["terminals"] and s[4] >> M["terminal"] & 1}
    live,todo = set(terminals),deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(),()):
            if s not in live:
                live.add(s)
                todo.append(s)
    return {"start":start,"edges":edges,"live":live,"terminals":terminals,
            "prefix_edges":base["prefix_edges"],"empty":start not in live}


def path(graph,start,terminal=None):
    todo,parent = deque([start]),{start:None}
    while todo:
        state = todo.popleft()
        if state == terminal or terminal is None and state in graph["terminals"]:
            letters = []
            while state != start:
                state,a = parent[state]
                letters.append(a)
            return tuple(reversed(letters))
        for t,a,b in graph["edges"][state]:
            if t in graph["live"] and t not in parent:
                parent[t] = (state,a)
                todo.append(t)
    raise AssertionError("no required live path")


def validate(model,values,g,f,s,p,r):
    if g["empty"]:
        return {"f":f,"s":s,"p":p,"r":r,"empty":True},None
    d,e = s & 1,p & 1
    w = lambda control,q,a:values[model.indices["weight",control,q,a]]
    initial = values[model.indices["offset",p]]-values[model.indices["offset",s]]
    q = 15*e
    for a in PREFIXES[d]:
        initial += w(p,q,a)
        q,_ = generator_action(a,q,4)
    for source,a,target,b in g["prefix_edges"]:
        initial += w(p,source[1],b)-w(s,source[0],a)
    start,live = g["start"],g["live"]
    distance,parent,depth = {start:initial},{},{start:0}
    todo,queued = deque([start]),{start}
    word,cycle_cert = None,None
    while todo and word is None:
        source = todo.popleft()
        queued.remove(source)
        for target,a,b in g["edges"][source]:
            if target not in live:
                continue
            cost = w(p,source[1],b)-w(s,source[0],a)
            value = distance[source]+cost
            if target not in distance or value > distance[target]:
                distance[target] = value
                parent[target] = (source,a,cost)
                depth[target] = depth[source]+1
                if depth[target] >= len(live):
                    node = target
                    for _ in live:
                        node = parent[node][0]
                    base,cycle,cycle_edges,gain = node,[],[],Fraction(0)
                    while True:
                        target_node = node
                        node,letter,delta = parent[node]
                        emitted = generator_action(letter,node[0],4)[1]
                        cycle.append(letter)
                        cycle_edges.append((list(node),letter,list(target_node),emitted))
                        gain += delta
                        if node == base:
                            break
                    assert gain > 0
                    cycle = tuple(reversed(cycle))
                    prefix,suffix = PREFIXES[f]+path(g,start,base),path(g,base)
                    trial = prefix+suffix
                    following = dual(trial)
                    assert following is not None
                    diff = rank_value(model,values,p,following[1])-rank_value(model,values,s,trial)
                    bound = -int(d == 0 and e == 1)
                    repeats = max(1,int((bound-diff)//gain)+1)
                    word = prefix+cycle*repeats+suffix
                    cycle_cert = {"f":f,"s":s,"p":p,"r":r,"base":list(base),
                                  "edges":list(reversed(cycle_edges)),"prefix":list(prefix),"suffix":list(suffix)}
                    break
                if target not in queued:
                    queued.add(target)
                    todo.append(target)
    bound = -int(d == 0 and e == 1)
    if word is None:
        assert set(distance) == live
        maximum = max(distance[t]-2*w(p,0,0) for t in g["terminals"])
        if maximum <= bound:
            return {"f":f,"s":s,"p":p,"r":r,"empty":False,"maximum":str(maximum),
                    "potential":[[list(t),str(distance[t])] for t in sorted(live)]},None
        node = next(t for t in g["terminals"] if distance[t]-2*w(p,0,0) == maximum)
        letters = []
        while node != start:
            node,a,delta = parent[node]
            letters.append(a)
        word = PREFIXES[f]+tuple(reversed(letters))
    first = dual(word)
    assert first is not None and first[0] == d and phi(word) == 0
    assert dual(first[1])[0] == e and member(machine(),tuple(reversed(word)))
    diff = rank_value(model,values,p,first[1])-rank_value(model,values,s,word)
    assert diff > bound
    return {"f":f,"s":s,"p":p,"r":r,"word":list(word),"following":list(first[1]),
            "branches":[d,e],"difference":str(diff),"bound":bound,"live_cycle":cycle_cert},word


def solve(model, numeric_path=None):
    A,b = model.sparse(),np.array(model.rhs,dtype=float)
    objective = np.array([float(k[0] == "weight") for k in model.variables])
    options = {"primal_feasibility_tolerance":1e-9,"dual_feasibility_tolerance":1e-9}
    primal = linprog(objective,A_ub=A,b_ub=b,bounds=[(None,None)]*len(objective),method="highs",options=options)
    if primal.success:
        values = [Fraction(float(x)).limit_denominator(10**8) for x in primal.x]
        try:
            exact_feasible(model,values)
        except AssertionError:
            (numeric_path or HERE/"first_image_numeric.json").write_text(json.dumps({"model_sha256":model.digest(),
                         "floating_values":[repr(float(x)) for x in primal.x]},indent=2)+"\n")
            values = recover(model,primal.x)
        return {"status":"exact_feasible","values":values}
    assert primal.status == 2, "no mathematical rank resolution"
    eq = vstack([A.transpose(),csr_matrix(b.reshape(1,-1))],format="csr")
    target = np.zeros(len(objective)+1)
    target[-1] = -1
    dual_solution = linprog(np.ones(len(model.rows)),A_eq=eq,b_eq=target,bounds=(0,None),method="highs",options=options)
    assert dual_solution.success
    selected = [i for i,x in enumerate(dual_solution.x) if x > 1e-10]
    floats = [dual_solution.x[i] for i in selected]
    support = [(i,Fraction(float(x)).limit_denominator(10**8)) for i,x in zip(selected,floats)]
    try:
        bound = exact_certificate(model,support)
    except AssertionError:
        support = recover_dual(model,selected,floats)
        bound = exact_certificate(model,support)
    return {"status":"exact_infeasible","bound":str(bound),
            "witness":[{"row":i,"weight":str(x),"label":model.labels[i]} for i,x in support]}


def main():
    original = machine()
    M = reverse_machine()
    graphs = {case:graph(*case,M) for case in product(range(2),repeat=3)}
    print(json.dumps({"graphs":[[list(case),len(g["live"]),sum(t in g["live"] for s in g["live"]
                      for t,a,b in g["edges"][s]),len(g["terminals"])] for case,g in graphs.items()]}),flush=True)
    words = {}
    for name in ("coupled_image_rank.json","signed_refinement.json"):
        for c in json.loads((HERE/name).read_text())["basis"]:
            if member(original,tuple(reversed(c["word"]))):
                words[tuple(c["word"])] = c
    words = [words[w] for w in sorted(words,key=lambda w:(len(w),w))]
    cone_rows = cones()
    stable,pred,edges = image_domain(cone_rows)
    model = necessary_model(words,stable,pred,edges)
    print(json.dumps({"variables":len(model.variables),"inequalities":len(model.rows),"admitted_words":len(words)}),flush=True)
    answer = solve(model)
    certs,counter = [],None
    if answer["status"] == "exact_feasible":
        for (s,p),r in sorted(edges.items()):
            for f in sorted(pred[s]):
                cert,word = validate(model,answer["values"],graphs[f,s & 1,p & 1],f,s,p,r)
                if word is not None:
                    counter = cert
                    break
                certs.append(cert)
            if counter is not None:
                break
    sources = (Path(__file__),HERE/"free_origin_image.py",HERE/"coupled_birth_rank.py",HERE/"coupled_image_rank.py",
               HERE/"signed_coupled_rank.py",HERE/"left_rank.py",HERE/"PREREGISTRATION.md")
    data = {"status":answer["status"],"basis":words,"right_cones":cone_rows,"stable_controls":sorted(stable),
            "predecessor_heads":[[s,sorted(pred[s])] for s in sorted(stable)],"variables":len(model.variables),
            "inequalities":len(model.rows),"model_sha256":model.digest(),"counterexample":counter,
            "descent_certificates":certs,"complete_coupled_controls":[] if counter is None else
                        [full_control(counter,counter["s"],counter["r"])],
            "graph_counts":[[list(case),len(g["live"]),sum(t in g["live"] for s in g["live"]
                      for t,a,b in g["edges"][s]),len(g["terminals"])] for case,g in graphs.items()],
            "all_onset_exclusion_proved":False,"representatives_closed":[],"all_word_rank_proved":False,
            "prefix_edges_are_one_orbit":False,"domain":"normalized first free-origin image L1 with mandatory P_f",
            "source_sha256":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    if answer["status"] == "exact_feasible":
        data["rank_values"] = [str(x) for x in answer["values"]]
        data["producer_all_word_descent"] = counter is None
    else:
        data.update(bound=answer["bound"],witness=answer["witness"])
    (HERE/"first_image_rank.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps({"status":data["status"],"descent_cases":len(certs),"counter":None if counter is None else
                     {k:counter[k] for k in ("f","s","p","difference","bound")}}),flush=True)


if __name__ == "__main__":
    main()
