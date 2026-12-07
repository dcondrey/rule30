from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_second_origin_image import machine, member, START, FINAL
from verify_left_rank import INV, PREFIXES
from verify_signed_coupled_rank import lower_graph
from verify_coupled_image_rank import domain, keys, transition, scope
from verify_coupled_universal_rank import check_control
from verify_first_image_rank import image_product
from verify_colored_graph_rank import inequality as graph_inequality

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def lower_image(f, d, color):
    language = machine()
    states = sorted(language)
    index = {s: i for i, s in enumerate(states)}
    back = {s: [] for s in states}
    for source in states:
        for a, _, _, target in language[source]:
            back[target].append((a, source))

    def epsilon(subset):
        result, todo = set(subset), deque(subset)
        while todo:
            for a, target in back[todo.popleft()]:
                if a == -1 and target not in result:
                    result.add(target)
                    todo.append(target)
        return result

    def advance(mask, a):
        subset = {s for s in states if mask >> index[s] & 1}
        return sum(1 << index[t] for t in epsilon({t for s in subset for b, t in back[s] if b == a}))

    mask = sum(1 << index[s] for s in epsilon({FINAL}))
    for a in PREFIXES[f]:
        mask = advance(mask, a)
    base = lower_graph(d)
    start = base["starts"][f] + (mask,)
    todo, reached, edges, reverse = deque([start]), {start}, {}, {}
    while todo:
        source = todo.popleft()
        outgoing = []
        for t, a in base["edges"][source[:3]]:
            target_mask = advance(source[3], a)
            if not target_mask or t not in base["live"]:
                continue
            target = t + (target_mask,)
            outgoing.append((target, a))
            reverse.setdefault(target, []).append(source)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[source] = outgoing
    terminals = {s for s in reached if s[:3] in base["terminals"] and s[2] == color and s[3] >> index[START] & 1}
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    assert start in live
    return {"start": start, "edges": edges, "live": live, "terminals": terminals}


def freeze(value):
    return tuple(map(freeze, value)) if isinstance(value, list) else value


def point(data, cones, stable, pred, graphs, lowers):
    assert data["status"] == "exact_finite_feasible" and data["color"] == 1
    expected = set(keys(stable))
    for f, s, p in data["complete_cases"]:
        expected.update(("image_potential", f, s, p, state) for state in graphs[f, s & 1, p & 1]["live"])
    for s in stable:
        for f in pred[s]:
            expected.update(("lower_image", s, f, state) for state in lowers[f, s & 1]["live"])
    x = {freeze(key): Fraction(v) for key, v in data["primal_values"]}
    assert set(x) == expected and len(x) == len(data["primal_values"]) == data["variables"]
    checked = 0
    for c in data["basis"]:
        assert member(machine(), tuple(reversed(c["word"]))) and c["word"][-1] == 1
        f = PREFIXES.index(tuple(c["word"][:4]))
        for s, p in {(s, p) for (s, r), p in cones.items() if s in stable}:
            if f in pred[s] and c["branches"] == [s & 1, p & 1]:
                row, bound = transition(c, s, p)
                assert sum(x[key] * a for key, a in row.items()) <= bound
                checked += 1
    for f, s, p in data["complete_cases"]:
        g = graphs[f, s & 1, p & 1]
        labels = [("graph_initial", f, s, p)]
        labels += [("graph_edge", f, s, p, source, a, target, b) for source in sorted(g["live"])
                   for target, a, b in g["edges"][source] if target in g["live"]]
        labels += [("graph_terminal", f, s, p, state) for state in sorted(g["terminals"])]
        for label in labels:
            row, bound = graph_inequality(data, label, cones, stable, pred, graphs, 1)
            assert sum(x[key] * a for key, a in row.items()) <= bound
            checked += 1
    bounds = []
    for s in sorted(stable):
        for f in sorted(pred[s]):
            g = lowers[f, s & 1]
            h = lambda state: x["lower_image", s, f, state]
            for source in g["live"]:
                for target, a in g["edges"][source]:
                    if target in g["live"]:
                        assert h(target) <= h(source) + x["weight", s, source[0], a]
                        checked += 1
            prefix = x["offset", s]
            q = 15 * (s & 1)
            for a in PREFIXES[f]:
                prefix += x["weight", s, q, a]
                q, _ = INV[a, q]
            assert q == g["start"][0]
            bounds.append(prefix + min(h(t) for t in g["terminals"]) - h(g["start"]))
    counts = [[list(case), len(g["live"]), sum(t in g["live"] for s in g["live"] for t, a in g["edges"][s]),
               len(g["terminals"])] for case, g in lowers.items()]
    assert data["lower_graph_counts"] == counts and checked == data["inequalities"]
    c = data["counterexample"]
    if c is None:
        assert data["producer_all_word_descent"] is True
        cases = {(f, s, p) for s, p in {(s, p) for (s, r), p in cones.items()} if s in stable for f in pred[s]}
        certs = data["descent_certificates"]
        assert len(certs) == len(cases) and {(c["f"], c["s"], c["p"]) for c in certs} == cases
        proxy = {**data, "complete_cases": list(map(list, cases))}
        for cert in certs:
            f, s, p, r = [cert[k] for k in ("f", "s", "p", "r")]
            assert cones[s, r] == p
            g = graphs[f, s & 1, p & 1]
            assert cert["empty"] == g["empty"]
            if g["empty"]:
                continue
            hs = {tuple(state): Fraction(v) for state, v in cert["potential"]}
            assert set(hs) == g["live"] and len(hs) == len(cert["potential"])
            y = {**x, **{("image_potential", f, s, p, state): v for state, v in hs.items()}}
            labels = [("graph_initial", f, s, p)]
            labels += [("graph_edge", f, s, p, source, a, target, b) for source in g["live"]
                       for target, a, b in g["edges"][source] if target in g["live"]]
            labels += [("graph_terminal", f, s, p, state) for state in g["terminals"]]
            for label in labels:
                row, bound = graph_inequality(proxy, label, cones, stable, pred, graphs, 1)
                assert sum(y[key] * a for key, a in row.items()) <= bound
            assert max(hs[t] - 2 * x["weight", p, 0, 0] for t in g["terminals"]) == Fraction(cert["maximum"])
    else:
        assert data["producer_all_word_descent"] is False and c["word"][-1] == 1
        assert member(machine(), tuple(reversed(c["word"])))
        assert c["f"] in pred[c["s"]] and cones[c["s"], c["r"]] == c["p"]
        row, bound = transition(c, c["s"], c["p"])
        assert sum(x[key] * a for key, a in row.items()) == Fraction(c["difference"]) > bound == c["bound"]
        check_control(data["complete_coupled_control"])
    return {"finite_inequalities": checked, "uniform_all_word_lower_bound": str(min(bounds)),
            "lower_bound_domains": len(bounds), "negative_letter_weights": sum(v < 0 for key, v in x.items() if key[0] == "weight"),
            "countergain": None if c is None else c["difference"], "counter_length": None if c is None else len(c["word"]),
            "universal_descent": c is None}


def main():
    data = json.loads((HERE / "signed_second_image.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    cones, stable, pred, edges = domain(data)
    graphs = {case: image_product(*case, color=1, language=machine(), endpoints=(START, FINAL))
              for case in product(range(2), repeat=3)}
    lowers = {(f, d): lower_image(f, d, 1) for f, d in product(range(2), repeat=2)}
    result = point(data, cones, stable, pred, graphs, lowers)
    negatives = []

    def bad_case(name, bad, fn):
        reject(fn, bad)
        negatives.append(name)

    validate = lambda d: point(d, cones, stable, pred, graphs, lowers)
    bad = copy.deepcopy(data)
    i = next(i for i, (key, v) in enumerate(bad["primal_values"]) if key[0] == "lower_image")
    bad["primal_values"].pop(i)
    bad_case("complete signed L2 lower-bound state omitted", bad, validate)
    bad = copy.deepcopy(data)
    bad["lower_graph_counts"][0][1] -= 1
    bad_case("signed L2 complete lower-language size altered", bad, validate)
    bad = copy.deepcopy(data)
    bad["counterexample"]["difference"] = str(Fraction(bad["counterexample"]["difference"]) + 1)
    bad_case("signed L2 exact countergain altered", bad, validate)
    bad = copy.deepcopy(data)
    bad["producer_all_word_descent"] = True
    bad_case("finite signed L2 feasibility promoted to universal descent", bad, validate)
    bad = copy.deepcopy(data)
    bad["complete_cases"].pop()
    bad_case("complete signed L2 descent case silently omitted", bad, validate)
    bad = copy.deepcopy(data)
    bad["color"] = 2
    bad_case("signed color1 table promoted to untested color2", bad, validate)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("signed L2 lower bound promoted to singleton exclusion", bad, scope)
    bad = copy.deepcopy(data)
    bad["prefix_edges_are_one_orbit"] = True
    bad_case("signed L2 independent cones spliced into one orbit", bad, scope)
    bad = copy.deepcopy(data["complete_coupled_control"])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("signed L2 full lawful tail truncated", bad, check_control)
    bad = copy.deepcopy(data["complete_coupled_control"])
    bad["singleton_origin"] = True
    bad_case("signed L2 finite control relabelled singleton", bad, check_control)
    sources = (Path(__file__), HERE / "verify_second_origin_image.py", HERE / "verify_signed_coupled_rank.py",
               HERE / "verify_colored_graph_rank.py", HERE / "verify_first_image_rank.py", HERE / "verify_coupled_image_rank.py",
               HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py", HERE / "verify_coverage.py",
               HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "signed_L2_uniform_all_word_lower_bound_proved": True, "validation": result,
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"signed_second_image.json": hashlib.sha256((HERE / "signed_second_image.json").read_bytes()).hexdigest()}}
    (HERE / "signed_second_image_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "validation", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
