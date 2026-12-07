from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from carry_width import build
from coupled_birth_rank import Model, cones
from coupled_image_rank import image_domain
from finite_bridge import block
from first_image_rank import graph, solve
from front_word_rank import recognizer, front_graph
from left_rank import PREFIXES, generator_action
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard_rank import augment

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    point = json.loads((HERE / "sparse_quotient.json").read_text())
    assert point["status"] == "producer_quotient_exact_feasible"
    state = json.loads((HERE / "sparse_quotient_input.json").read_text())
    support = {tuple(key) for key in point["support"]}
    stable, pred, controls = image_domain(cones())
    finite = build(state, stable, pred, controls, 4)
    model, seen, multiplicities = Model(), {}, []
    for key in finite.variables:
        if key[0] == "offset" or key in support:
            model.var(key)

    def row(terms, bound, label):
        coefficients = Counter()
        for key, a in terms:
            coefficients[model.var(key)] += a
        clean = tuple(sorted((j, int(a)) for j, a in coefficients.items() if a))
        signature = (clean, int(bound))
        if signature in seen:
            multiplicities[seen[signature]] += 1
            return
        seen[signature] = len(model.rows)
        multiplicities.append(1)
        model.row([(model.variables[j], a) for j, a in clean], bound, label)

    for coefficients, bound, label in zip(finite.rows, finite.rhs, finite.labels):
        row([(finite.variables[j], a) for j, a in coefficients.items()
             if finite.variables[j][0] == "offset" or finite.variables[j] in support], bound, ("finite", label))
    grouped = defaultdict(list)
    for (s, p), r in sorted(controls.items()):
        for f in sorted(pred[s]):
            grouped[f, s & 1, p & 1, block(p & 31) & 1].append((s, p, r))
    cases = []
    for case, pairs in sorted(grouped.items()):
        f, d, e, g = case
        full = augment(front_graph(graph(f, d, e, reverse_machine()), recognizer(1), f), *case)
        states = sorted(full["live"])
        print(json.dumps({"geometric_case": case, "live": len(states), "control_cases": len(pairs)}), flush=True)
        if full["empty"]:
            cases.extend({"case": [f, s, p, r], "empty": True} for s, p, r in pairs)
            continue
        ids = {node: i for i, node in enumerate(states)}
        for s, p, r in pairs:
            local_support = {key for key in support if key[1] in (s, p)}
            bound = -int(d == 0 and e == 1)
            if not local_support:
                row([(("offset", p), 1), (("offset", s), -1)], bound, ("constant_case", f, s, p, r))
                cases.append({"case": [f, s, p, r], "empty": False, "identically_constant_rank_difference": True})
                continue
            ii, jj, weighted = [], [], []
            for node in states:
                for target, a, b in full["edges"][node]:
                    if target not in ids:
                        continue
                    terms = Counter()
                    if ("weight", p, node[1], b) in support:
                        terms["weight", p, node[1], b] += 1
                    if ("weight", s, node[0], a) in support:
                        terms["weight", s, node[0], a] -= 1
                    clean = {key: v for key, v in terms.items() if v}
                    weighted.append((node, target, a, b, clean))
                    if not clean:
                        ii.append(ids[node])
                        jj.append(ids[target])
            matrix = coo_matrix(([1] * len(ii), (ii, jj)), shape=(len(states), len(states))).tocsr()
            count, labels = connected_components(matrix, directed=True, connection="strong")
            first = {}
            for i, label in enumerate(labels):
                first.setdefault(int(label), i)
            canonical = {label: i for i, label in enumerate(sorted(first, key=first.get))}
            components = [canonical[int(label)] for label in labels]
            h = lambda node: ("potential", f, s, p, components[ids[node]])
            terms = [(("offset", p), 1), (("offset", s), -1), (h(full["start"]), -1)]
            q = 15 * e
            for a in PREFIXES[d]:
                key = ("weight", p, q, a)
                if key in support:
                    terms.append((key, 1))
                q, _ = generator_action(a, q, 4)
            for node, a, target, b in full["prefix_edges"]:
                for key, coefficient in ((("weight", p, node[1], b), 1), (("weight", s, node[0], a), -1)):
                    if key in support:
                        terms.append((key, coefficient))
            row(terms, 0, ("initial", f, s, p, r))
            for node, target, a, b, coefficients in weighted:
                row([(h(node), 1), (h(target), -1), *coefficients.items()], 0, ("edge", f, s, p, r, node, target, a, b))
            for terminal in sorted(full["terminals"]):
                terms = [(h(terminal), 1)]
                key = ("weight", p, 0, 0)
                if key in support:
                    terms.append((key, -2))
                row(terms, bound, ("terminal", f, s, p, r, terminal))
            summary = {"case": [f, s, p, r], "empty": False, "live_states": len(states), "live_edges": len(weighted),
                       "zero_edges": len(ii), "quotient_components": int(count),
                       "component_map_sha256": hashlib.sha256(json.dumps(components, separators=(",", ":")).encode()).hexdigest()}
            cases.append(summary)
            print(json.dumps(summary), flush=True)
        checkpoint = {"geometric_cases_completed": len({tuple(c["case"])[:1] for c in cases}),
                      "control_cases_completed": len(cases), "variables": len(model.variables), "rows": len(model.rows), "cases": cases}
        save(HERE / "sparse_universal_state.json", checkpoint)
    data = {"cases": cases, "support": sorted(support), "variables": len(model.variables), "inequalities": len(model.rows),
            "model_sha256": model.digest(), "row_multiplicities": multiplicities,
            "residue": 1, "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": []}
    sources = (Path(__file__), HERE / "carry_width.py", HERE / "SPARSE_UNIVERSAL_PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    data["artifact_sha256"] = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                               for name in ("sparse_quotient.json", "sparse_quotient_input.json")}
    save(HERE / "sparse_universal.json", {**data, "status": "model_built_solver_pending"})
    try:
        result = solve(model, HERE / "sparse_universal_numeric.json")
    except AssertionError as error:
        data.update(status="unresolved", error=str(error), solver_outcome=None)
    else:
        data.update(result)
        if "values" in data:
            data["values"] = [str(v) for v in data["values"]]
        data["status"] = "producer_" + result["status"]
    save(HERE / "sparse_universal.json", data)
    print(json.dumps({"status": data["status"], "variables": len(model.variables), "inequalities": len(model.rows)}), flush=True)


if __name__ == "__main__":
    main()
