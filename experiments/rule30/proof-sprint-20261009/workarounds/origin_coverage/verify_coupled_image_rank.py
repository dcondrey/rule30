from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_left_rank import INV, PREFIXES, dual, rank
from verify_coupled_universal_rank import graph, cone_map, check_control

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def domain(data):
    cones = cone_map(data)
    edges = {(s, p) for (s, r), p in cones.items()}
    stable = {p for s, p in edges}
    assert {p for s, p in edges if s in stable} == stable
    pred = {s: {r & 1 for r, p in edges if r in stable and p == s} for s in stable}
    assert data["stable_controls"] == sorted(stable)
    assert data["predecessor_heads"] == [[s, sorted(pred[s])] for s in sorted(stable)]
    return cones, stable, pred, {edge for edge in edges if edge[0] in stable}


def image_graph(f, d, e):
    g = graph(d, e)
    start, prefix = g["start"], []
    for a in PREFIXES[f]:
        target, _, b = next(x for x in g["edges"][start] if x[1] == a)
        assert target in g["live"]
        prefix.append((start, a, target, b))
        start = target
    reached, todo = {start}, deque([start])
    while todo:
        for t, a, b in g["edges"][todo.popleft()]:
            if t in g["live"] and t not in reached:
                reached.add(t)
                todo.append(t)
    return {**g, "start": start, "live": reached, "prefix_edges": prefix,
            "terminals": reached & g["terminals"]}


def keys(stable):
    result = []
    for s in sorted(stable):
        result.append(("offset", s))
        result.extend(("weight", s, q, a) for q, a in product(range(16), range(3)))
    return result


def features(word, d):
    q, counts = 15*d, Counter()
    for a in word:
        counts[q, a] += 1
        q, _ = INV[a, q]
    assert q == 0
    return counts


def transition(case, s, p):
    u, v = tuple(case["word"]), tuple(case["following"])
    first, second = dual(u), dual(v)
    assert rank(u)[0] == 0 and u[-1] != 0 and first is not None and second is not None
    assert first == (s & 1, v) and second[0] == p & 1
    assert case["branches"] == [s & 1, p & 1]
    row = Counter({("offset", p): 1})
    row["offset", s] -= 1
    for (q, a), count in features(v, p & 1).items():
        row["weight", p, q, a] += count
    for (q, a), count in features(u, s & 1).items():
        row["weight", s, q, a] -= count
    return row, -int(s & 1 == 0 and p & 1 == 1)


def cycle_row(cycle, cones, pred, graphs):
    f, s, p, r = [cycle[k] for k in ("f", "s", "p", "r")]
    assert f in pred[s] and cones[s, r] == p
    g = graphs[f, s & 1, p & 1]
    node = graph(s & 1, p & 1)["start"]
    assert tuple(cycle["prefix"][:4]) == PREFIXES[f]
    for a in cycle["prefix"]:
        node = next(t for t, c, b in g["edges"][node] if c == a)
    base = tuple(cycle["base"])
    assert node == base and base in g["live"] and cycle["edges"]
    row = Counter()
    for source, a, target, b in cycle["edges"]:
        source, target = tuple(source), tuple(target)
        assert source == node and source in g["live"] and target in g["live"]
        assert (target, a, b) in g["edges"][source]
        row["weight", p, source[1], b] += 1
        row["weight", s, source[0], a] -= 1
        node = target
    assert node == base
    for a in cycle["suffix"]:
        node = next(t for t, c, b in g["edges"][node] if c == a)
    assert node in g["terminals"]
    return row, 0


def inequality(data, label, cones, stable, pred, graphs):
    kind, *args = label
    if kind == "nonnegative":
        s, q, a = args
        assert s in stable and q in range(16) and a in range(3)
        return Counter({("weight", s, q, a): -1}), 0
    i, f, s, p, r = args
    assert s in stable and f in pred[s] and cones[s, r] == p
    if kind == "live_cycle":
        cycle = data["live_cycles"][i]
        assert [cycle[k] for k in ("f", "s", "p", "r")] == [f, s, p, r]
        return cycle_row(cycle, cones, pred, graphs)
    assert kind == "transition"
    case = data["basis"][i]
    assert tuple(case["word"][:4]) == PREFIXES[f]
    return transition(case, s, p)


def validate_refinements(data, stable, pred, cones, graphs):
    for c in data["refinements"]:
        f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
        assert f in pred[s] and cones[s, r] == p and tuple(c["word"][:4]) == PREFIXES[f]
        x = dict(zip(keys(stable), map(Fraction, c["candidate_values"])))
        assert len(x) == 49*len(stable)
        row, bound = transition(c, s, p)
        delta = sum(x[key]*a for key, a in row.items())
        assert delta == Fraction(c["difference"]) > bound == c["bound"]
        check_control(c["complete_coupled_control"])
        if c["live_cycle"] is not None:
            cycle_row(c["live_cycle"], cones, pred, graphs)


def check_farkas(data, cones, stable, pred, graphs):
    answer = data["bounded_model"]
    assert answer["status"] == "exact_infeasible"
    total, bound = Counter(), Fraction(0)
    for item in answer["witness"]:
        weight = Fraction(item["weight"])
        assert weight > 0
        row, rhs = inequality(data, item["label"], cones, stable, pred, graphs)
        for key, c in row.items():
            total[key] += weight*c
        bound += weight*rhs
    assert all(v == 0 for v in total.values()) and bound == Fraction(answer["bound"]) < 0
    return {"rows": len(answer["witness"]), "bound": str(bound)}


def scope(data):
    assert data["all_word_rank_proved"] is False and data["all_onset_exclusion_proved"] is False
    assert data["representatives_closed"] == [] and data["prefix_edges_are_one_orbit"] is False


def main():
    data = json.loads((HERE / "coupled_image_rank.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    cones, stable, pred, edges = domain(data)
    graphs = {(f,d,e): image_graph(f,d,e) for f,d,e in product(range(2), repeat=3)}
    counts = [[list(case), list(g["start"]), len(g["live"]),
               sum(t in g["live"] for s in g["live"] for t,a,b in g["edges"][s]),
               len(g["terminals"])] for case,g in graphs.items()]
    assert data["graph_counts"] == counts and data["variables"] == len(keys(stable))
    validate_refinements(data, stable, pred, cones, graphs)
    for case in data["complete_coupled_controls"]:
        check_control(case)
    result = check_farkas(data, cones, stable, pred, graphs)
    negatives = []
    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)
    bad = copy.deepcopy(data)
    bad["stable_controls"].pop()
    bad_case("legal image control omitted", bad, domain)
    bad = copy.deepcopy(data)
    bad["predecessor_heads"][0][1] = []
    bad_case("necessary predecessor head omitted", bad, domain)
    bad = copy.deepcopy(data)
    bad["bounded_model"]["witness"][0]["weight"] = str(2*Fraction(bad["bounded_model"]["witness"][0]["weight"]))
    bad_case("rational multiplier changed", bad, lambda d: check_farkas(d, cones, stable, pred, graphs))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("rank-class refutation promoted to goal conclusion", bad, scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("independent cones promoted to a single orbit", bad, scope)
    bad = copy.deepcopy(data)
    bad["refinements"][0]["difference"] = "0"
    bad_case("counterexample rank gain erased", bad, lambda d: validate_refinements(d, stable, pred, cones, graphs))
    bad = copy.deepcopy(data["refinements"][0]["complete_coupled_control"])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("complete evolving legal tail truncated", bad, check_control)
    bad = copy.deepcopy(data["refinements"][0]["complete_coupled_control"])
    bad["singleton_origin"] = True
    bad_case("finite nonsingleton countercontrol relabelled", bad, check_control)
    bad = copy.deepcopy(data)
    bad["live_cycles"][0]["edges"][0][3] ^= 1
    bad_case("pump-cycle emitted letter altered", bad,
             lambda d: cycle_row(d["live_cycles"][0], cones, pred, graphs))
    bad = copy.deepcopy(data)
    bad["live_cycles"][0]["prefix"][0] = 0
    bad_case("pump-cycle mandatory input prefix omitted", bad,
             lambda d: cycle_row(d["live_cycles"][0], cones, pred, graphs))
    sources = (Path(__file__), HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py",
               HERE / "verify_origin_defects.py", HERE / "verify_coverage.py", HERE / "RESULTS.md",
               HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "image_controls": len(stable), "prefix_edges": len(edges),
               "graph_counts": counts, "exact_farkas": result, "candidate_counterexamples": len(data["refinements"]),
               "complete_coupled_controls": len(data["complete_coupled_controls"]),
               "nonnegative_image_domain_birth_rank_refuted": True, "all_onset_exclusion_proved": False,
               "representatives_closed": [], "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"coupled_image_rank.json": hashlib.sha256((HERE / "coupled_image_rank.json").read_bytes()).hexdigest()}}
    (HERE / "coupled_image_rank_verification.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps({k:receipt[k] for k in ("verified", "image_controls", "prefix_edges", "exact_farkas",
                                          "candidate_counterexamples", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
