from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_free_origin_image import machine, closure, member, START, FINAL
from verify_left_rank import INV, PREFIXES, dual
from verify_coupled_image_rank import domain, image_graph, keys, transition, scope
from verify_coupled_universal_rank import check_control

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def image_product(f, d, e, color=None, language=None, endpoints=None):
    language = machine() if language is None else language
    language_start, language_final = (START, FINAL) if endpoints is None else endpoints
    states = sorted(language)
    index = {s: i for i, s in enumerate(states)}
    backward = {s: [] for s in states}
    for s in states:
        for a, _, _, t in language[s]:
            backward[t].append((a, s))

    def epsilon(subset):
        result, todo = set(subset), deque(subset)
        while todo:
            for a, t in backward[todo.popleft()]:
                if a == -1 and t not in result:
                    result.add(t)
                    todo.append(t)
        return result

    def advance(mask, a):
        subset = {s for s in states if mask >> index[s] & 1}
        return sum(1 << index[t] for t in epsilon({t for s in subset for b, t in backward[s] if b == a}))

    mask = sum(1 << index[s] for s in epsilon({language_final}))
    base = image_graph(f, d, e)
    for a in PREFIXES[f]:
        mask = advance(mask, a)
    start = base["start"] + (mask,)
    reached, todo, edges, reverse = {start}, deque([start]), {}, {}
    while todo:
        source = todo.popleft()
        outgoing = []
        for t, a, b in base["edges"][source[:4]]:
            target_mask = advance(source[4], a)
            if t not in base["live"] or not target_mask:
                continue
            target = t + (target_mask,)
            outgoing.append((target, a, b))
            reverse.setdefault(target, []).append(source)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[source] = outgoing
    terminals = {s for s in reached if s[:4] in base["terminals"] and s[4] >> index[language_start] & 1
                 and (color is None or s[3] == color)}
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    return {"start": start, "edges": edges, "live": live, "terminals": terminals,
            "prefix_edges": base["prefix_edges"], "empty": start not in live}


def walk(g, node, letters):
    for a in letters:
        node = next(t for t, b, _ in g["edges"][node] if b == a and t in g["live"])
    return node


def cycle_row(c, cones, pred, graphs):
    f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
    assert f in pred[s] and cones[s, r] == p
    g = graphs[f, s & 1, p & 1]
    assert tuple(c["prefix"][:4]) == PREFIXES[f]
    node = walk(g, g["start"], c["prefix"][4:])
    base = tuple(c["base"])
    assert node == base and base in g["live"] and c["edges"]
    row = Counter()
    for source, a, target, b in c["edges"]:
        source, target = tuple(source), tuple(target)
        assert source == node and source in g["live"] and target in g["live"]
        assert (target, a, b) in g["edges"][source]
        row["weight", p, source[1], b] += 1
        row["weight", s, source[0], a] -= 1
        node = target
    assert node == base and walk(g, node, c["suffix"]) in g["terminals"]
    return row, 0


def inequality(data, label, cones, stable, pred, graphs, color=None):
    kind, *args = label
    if kind == "nonnegative":
        s, q, a = args
        assert s in stable and q in range(16) and a in range(3)
        return Counter({("weight", s, q, a): -1}), 0
    i, f, s, p, r = args
    assert s in stable and f in pred[s] and cones[s, r] == p
    if kind == "live_cycle":
        c = data["live_cycles"][i]
        assert [c[k] for k in ("f", "s", "p", "r")] == [f, s, p, r]
        return cycle_row(c, cones, pred, graphs)
    assert kind == "transition"
    c = data["basis"][i]
    u = tuple(c["word"])
    assert u[:4] == PREFIXES[f] and member(machine(), tuple(reversed(u)))
    if color is not None:
        assert u[-1] == color and c["following"][-1] == color
    return transition(c, s, p)


def farkas(data, cones, stable, pred, graphs, color=None):
    assert data["status"] == "exact_infeasible"
    total, bound, kinds = Counter(), Fraction(0), Counter()
    for item in data["witness"]:
        weight = Fraction(item["weight"])
        assert weight > 0
        row, rhs = inequality(data, item["label"], cones, stable, pred, graphs, color)
        for key, a in row.items():
            total[key] += weight * a
        bound += weight * rhs
        kinds[item["label"][0]] += 1
    assert all(v == 0 for v in total.values()) and bound == Fraction(data["bound"]) < 0
    return {"rows": len(data["witness"]), "bound": str(bound), "row_types": dict(kinds)}


def refinements(data, cones, stable, pred, graphs, color=None):
    for c in data["refinements"]:
        f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
        assert f in pred[s] and cones[s, r] == p and tuple(c["word"][:4]) == PREFIXES[f]
        assert member(machine(), tuple(reversed(c["word"])))
        if color is not None:
            assert c["word"][-1] == c["following"][-1] == color
        x = dict(zip(keys(stable), map(Fraction, c["candidate_rank_values"])))
        assert len(x) == len(c["candidate_rank_values"]) == 49 * len(stable)
        assert all(v >= 0 for key, v in x.items() if key[0] == "weight")
        row, bound = transition(c, s, p)
        assert sum(x[key] * a for key, a in row.items()) == Fraction(c["difference"]) > bound == c["bound"]
        check_control(c["complete_coupled_control"])
        if c["live_cycle"] is not None:
            cycle_row(c["live_cycle"], cones, pred, graphs)


def potentials(data, cones, stable, pred, graphs):
    x = dict(zip(keys(stable), map(Fraction, data["rank_values"])))
    assert len(x) == len(data["rank_values"]) == 49 * len(stable)
    assert all(v >= 0 for key, v in x.items() if key[0] == "weight")
    expected = {(f, s, p) for s, p in {(s, p) for (s, r), p in cones.items()} if s in stable for f in pred[s]}
    certs = data["descent_certificates"]
    assert len(certs) == len(expected) and {(c["f"], c["s"], c["p"]) for c in certs} == expected
    w = lambda s, q, a: x["weight", s, q, a]
    for c in certs:
        f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
        assert cones[s, r] == p
        g = graphs[f, s & 1, p & 1]
        assert c["empty"] == g["empty"]
        if g["empty"]:
            continue
        hs = {tuple(t): Fraction(v) for t, v in c["potential"]}
        assert set(hs) == g["live"] and len(hs) == len(c["potential"])
        initial = x["offset", p] - x["offset", s]
        q = 15 * (p & 1)
        for a in PREFIXES[s & 1]:
            initial += w(p, q, a)
            q, _ = INV[a, q]
        for source, a, target, b in g["prefix_edges"]:
            initial += w(p, source[1], b) - w(s, source[0], a)
        assert hs[g["start"]] >= initial
        for source in g["live"]:
            for target, a, b in g["edges"][source]:
                if target in g["live"]:
                    assert hs[target] >= hs[source] + w(p, source[1], b) - w(s, source[0], a)
        maximum = max(hs[t] - 2 * w(p, 0, 0) for t in g["terminals"])
        assert maximum == Fraction(c["maximum"]) <= -int(s & 1 == 0 and p & 1 == 1)
    return len(certs)


def main():
    data = json.loads((HERE / "first_image_refinement.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    cones, stable, pred, edges = domain(data)
    graphs = {case: image_product(*case) for case in product(range(2), repeat=3)}
    counts = [[list(case), len(g["live"]), sum(t in g["live"] for s in g["live"] for t, a, b in g["edges"][s]),
               len(g["terminals"])] for case, g in graphs.items()]
    assert data["graph_counts"] == counts and data["variables"] == len(keys(stable))
    result = farkas(data, cones, stable, pred, graphs)
    refinements(data, cones, stable, pred, graphs)
    for c in data["complete_coupled_controls"]:
        check_control(c)
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    check = lambda d: farkas(d, cones, stable, pred, graphs)
    bad = copy.deepcopy(data)
    bad["witness"][0]["weight"] = str(2 * Fraction(bad["witness"][0]["weight"]))
    bad_case("first-image rational multiplier altered", bad, check)
    bad = copy.deepcopy(data)
    bad["bound"] = "0"
    bad_case("first-image exact contradiction erased", bad, check)
    bad = copy.deepcopy(data)
    c = bad["live_cycles"][0]
    c["base"][4] ^= 1
    bad_case("image subset at pump base altered", bad, lambda d: cycle_row(d["live_cycles"][0], cones, pred, graphs))
    bad = copy.deepcopy(data)
    bad["live_cycles"][0]["edges"][0][3] ^= 1
    bad_case("first-image pump emitted letter altered", bad, lambda d: cycle_row(d["live_cycles"][0], cones, pred, graphs))
    bad = copy.deepcopy(data)
    bad["refinements"][0]["difference"] = "0"
    bad_case("first-image finite countergain erased", bad, lambda d: refinements(d, cones, stable, pred, graphs))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("first-image template refutation promoted to singleton exclusion", bad, scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("first-image local cones spliced into one orbit", bad, scope)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("first-image full evolving legal tail discarded", bad, check_control)
    bad = copy.deepcopy(data["complete_coupled_controls"][0])
    bad["singleton_origin"] = True
    bad_case("first-image arbitrary finite control relabelled singleton", bad, check_control)
    sources = (Path(__file__), HERE / "verify_free_origin_image.py", HERE / "verify_coupled_image_rank.py",
               HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py", HERE / "verify_coverage.py",
               HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "nonnegative_first_image_birth_rank_refuted": True, "exact_farkas": result,
               "candidate_counterexamples": len(data["refinements"]), "complete_coupled_controls": len(data["complete_coupled_controls"]),
               "graph_counts": counts, "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"first_image_refinement.json": hashlib.sha256((HERE / "first_image_refinement.json").read_bytes()).hexdigest()}}
    (HERE / "first_image_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "exact_farkas", "candidate_counterexamples",
                                            "complete_coupled_controls", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
