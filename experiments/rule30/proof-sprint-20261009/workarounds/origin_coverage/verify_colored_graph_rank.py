from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_left_rank import INV, PREFIXES
from verify_coupled_image_rank import domain, scope, keys, transition
from verify_coupled_universal_rank import check_control
from verify_first_image_rank import image_product, inequality as finite_inequality, refinements, potentials, cycle_row

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def inequality(data, label, cones, stable, pred, graphs, color):
    kind, *args = label
    if not kind.startswith("graph_"):
        return finite_inequality(data, label, cones, stable, pred, graphs, color)
    f, s, p, *rest = args
    assert s in stable and f in pred[s] and p in {v for (a, r), v in cones.items() if a == s}
    assert [f, s, p] in data["complete_cases"]
    g = graphs[f, s & 1, p & 1]
    h = lambda state: ("image_potential", f, s, p, tuple(state))
    row = Counter()
    if kind == "graph_initial":
        assert not rest
        row["offset", p] += 1
        row["offset", s] -= 1
        row[h(g["start"])] -= 1
        q = 15 * (p & 1)
        for a in PREFIXES[s & 1]:
            row["weight", p, q, a] += 1
            q, _ = INV[a, q]
        for source, a, target, b in g["prefix_edges"]:
            row["weight", p, source[1], b] += 1
            row["weight", s, source[0], a] -= 1
        return row, 0
    if kind == "graph_terminal":
        state, = rest
        state = tuple(state)
        assert state in g["terminals"] and state[3] == color
        row[h(state)] += 1
        row["weight", p, 0, 0] -= 2
        return row, -int(s & 1 == 0 and p & 1 == 1)
    assert kind == "graph_edge"
    source, a, target, b = rest
    source, target = tuple(source), tuple(target)
    assert source in g["live"] and target in g["live"] and (target, a, b) in g["edges"][source]
    row[h(source)] += 1
    row[h(target)] -= 1
    row["weight", p, source[1], b] += 1
    row["weight", s, source[0], a] -= 1
    return row, 0


def farkas(data, cones, stable, pred, graphs, color):
    assert data["color"] == color and data["status"] == "exact_infeasible"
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


def probe(c, cones, stable, pred, edges, graphs):
    b = c["color"]
    assert c["status"] == "exact_feasible" and c["producer_all_word_descent"] is False
    x = dict(zip(keys(stable), map(Fraction, c["rank_values"])))
    assert len(x) == len(c["rank_values"]) == 49 * len(stable)
    assert all(v >= 0 for key, v in x.items() if key[0] == "weight")
    checked = 48 * len(stable)
    for word in c["basis"]:
        assert word["word"][-1] == word["following"][-1] == b
        f = PREFIXES.index(tuple(word["word"][:4]))
        for s, p in edges:
            if f not in pred[s] or word["branches"] != [s & 1, p & 1]:
                continue
            row, bound = transition(word, s, p)
            assert sum(x[key] * a for key, a in row.items()) <= bound
            checked += 1
    for cycle in c["live_cycles"]:
        row, bound = cycle_row(cycle, cones, pred, graphs)
        assert sum(x[key] * a for key, a in row.items()) <= bound
        checked += 1
    assert checked == c["inequalities"]
    counter = {**c["counterexample"], "candidate_rank_values": c["rank_values"],
               "complete_coupled_control": c["complete_coupled_control"]}
    refinements({"refinements": [counter]}, cones, stable, pred, graphs, b)
    return {"color": b, "finite_inequalities": checked, "countergain": counter["difference"], "bound": counter["bound"]}


def main():
    data = json.loads((HERE / "colored_graph_refinement.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    cones, stable, pred, edges = domain(data)
    results, graphs_by_color = [], {}
    assert [c["color"] for c in data["colors"]] == [1, 2]
    for c in data["colors"]:
        b = c["color"]
        graphs = {case: image_product(*case, color=b) for case in product(range(2), repeat=3)}
        graphs_by_color[b] = graphs
        assert all(not g["empty"] for g in graphs.values())
        assert all(word["word"][-1] == b for word in c["basis"])
        refinements(c, cones, stable, pred, graphs, b)
        for control in c.get("complete_coupled_controls", ()):
            check_control(control)
        if c["status"] == "exact_infeasible":
            result = farkas(c, cones, stable, pred, graphs, b)
            assert c["producer_all_word_descent"] is False
        else:
            assert c["status"] == "exact_feasible" and c["producer_all_word_descent"] is True
            result = {"universal_descent_cases": potentials(c, cones, stable, pred, graphs)}
        results.append({"color": b, "status": c["status"], "validation": result,
                        "complete_graph_cases": len(c["complete_cases"]), "candidate_counterexamples": len(c["refinements"]),
                        "complete_coupled_controls": len(c.get("complete_coupled_controls", ()))})
    probes = json.loads((HERE / "colored_image_rank.json").read_text())
    for name, digest in probes["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(probes)
    probe_results = [probe(c, cones, stable, pred, edges, graphs_by_color[c["color"]]) for c in probes["colors"]]
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    for b, c in enumerate(data["colors"], 1):
        graphs = graphs_by_color[b]
        if c["status"] == "exact_infeasible":
            check = lambda d: farkas(d, cones, stable, pred, graphs, b)
            bad = copy.deepcopy(c)
            bad["witness"][0]["weight"] = str(2 * Fraction(bad["witness"][0]["weight"]))
            bad_case(f"color {b} multiplier altered", bad, check)
            bad = copy.deepcopy(c)
            bad["bound"] = "0"
            bad_case(f"color {b} contradiction erased", bad, check)
            bad = copy.deepcopy(c)
            item = next(x for x in bad["witness"] if x["label"][0] == "graph_edge")
            item["label"][-2][4] ^= 1
            bad_case(f"color {b} exact image-product edge altered", bad, check)
            bad = copy.deepcopy(c)
            item = next(x for x in bad["witness"] if x["label"][0] == "graph_terminal")
            item["label"][-1][3] = 3 - b
            bad_case(f"color {b} accepts the opposite terminal parity", bad, check)
        else:
            bad = copy.deepcopy(c)
            bad["descent_certificates"].pop()
            bad_case(f"color {b} universal prefix case omitted", bad, lambda d: potentials(d, cones, stable, pred, graphs))
        bad = copy.deepcopy(c)
        bad["refinements"][0]["difference"] = str(Fraction(bad["refinements"][0]["difference"]) + 1)
        bad_case(f"color {b} exact candidate gain erased", bad, lambda d: refinements(d, cones, stable, pred, graphs, b))
        bad = copy.deepcopy(probes["colors"][b - 1])
        bad["counterexample"]["difference"] = str(Fraction(bad["counterexample"]["difference"]) + 1)
        bad_case(f"color {b} saved first-probe gain altered", bad, lambda d: probe(d, cones, stable, pred, edges, graphs))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("colored rank result promoted to all three exclusions", bad, scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("colored independent cones spliced into one orbit", bad, scope)
    control = copy.deepcopy(data["colors"][0]["refinements"][0]["complete_coupled_control"])
    control["singleton_origin"] = True
    bad_case("colored finite control relabelled singleton", control, check_control)
    sources = (Path(__file__), HERE / "verify_first_image_rank.py", HERE / "verify_free_origin_image.py",
               HERE / "verify_coupled_image_rank.py", HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py",
               HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "colors": results, "finite_probes": probe_results,
               "all_word_colored_rank_proved": all(c["status"] == "exact_feasible" for c in data["colors"]),
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                                   for name in ("colored_graph_refinement.json", "colored_image_rank.json")}}
    (HERE / "colored_graph_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "colors", "all_word_colored_rank_proved", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
