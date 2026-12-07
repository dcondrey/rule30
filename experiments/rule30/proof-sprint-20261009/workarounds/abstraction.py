from __future__ import annotations

import json
from collections import Counter
from itertools import product
from pathlib import Path

from core import FailureGraph, failure, failure_successors, raw_successors, twist

HERE = Path(__file__).resolve().parent


def quotient(s, graph, components, refined=False):
    m, n, a, b, lower = s
    p = (m & 15, n & 15, a & 15, b & 15, lower)
    if failure(p[0], p[1], 4) and failure(p[2], p[3], 4):
        return ("component", components[graph.node(p)])
    return ("escape", *p) if refined else ("escape", lower)


def main():
    summaries, top = [], None
    for height in range(1, 5):
        graph = FailureGraph(height)
        components, groups = graph.components()
        recurrent = [c for c in groups if len(c) > 1 or any(t == c[0] for _, t in graph.edges(c[0]))]
        separated = all(components[v] != components[graph.node(twist(graph.state(v)))]
                        for v in range(graph.size))
        assert separated
        representatives = {k: min(c) for k, c in enumerate(groups)}
        pairs = []
        for members in recurrent:
            c = components[members[0]]
            jc = components[graph.node(twist(graph.state(members[0])))]
            if representatives[c] < representatives[jc]:
                pairs.append({"component": c, "partner": jc, "size": len(members),
                              "representative": list(graph.state(representatives[c])),
                              "partner_representative": list(graph.state(representatives[jc]))})
        toggle_edges = sum(ell != "." and components[t] == components[v]
                           for members in recurrent for v in members for ell, t in graph.edges(v))
        summaries.append({"height": height, "states": graph.size,
                          "recurrent_states": sum(map(len, recurrent)), "recurrent_sccs": len(recurrent),
                          "component_sizes": dict(Counter(map(len, recurrent))),
                          "intra_scc_toggle_edges": toggle_edges, "J_fixed_sccs": 0,
                          "pairs": pairs})
        if height == 4:
            top = graph, components, groups
        print(json.dumps({k: v for k, v in summaries[-1].items() if k != "pairs"}), flush=True)
    graph, components, groups = top
    witness = None
    cols = [(m, n) for m in range(32) for n in range(32) if failure(m, n, 5)]
    for first, second, lower in product(cols, cols, (0, 2)):
        s = (*first, *second, lower)
        if quotient(s, graph, components)[0] != "escape":
            continue
        for ell, t in failure_successors(s, 5):
            if quotient(t, graph, components) == quotient(twist(s), graph, components):
                witness = {"height": 5, "source": list(s), "twisted_source": list(twist(s)),
                           "letter": ell, "target": list(t),
                           "pi_source": quotient(s, graph, components),
                           "pi_target": quotient(t, graph, components),
                           "pi_twisted_source": quotient(twist(s), graph, components),
                           "refined_target": quotient(t, graph, components, True),
                           "refined_twisted_source": quotient(twist(s), graph, components, True)}
                break
        if witness:
            break
    assert witness and witness["refined_target"] != witness["refined_twisted_source"]
    assert witness["source"] != witness["twisted_source"]
    assert witness["target"] != witness["twisted_source"]
    # Projection of every height-five edge is the same labelled raw height-four edge.
    projected_checks = 0
    for m, n in product(range(32), repeat=2):
        for a, b in ((0, 0), (1, 17), (31, 16)):
            for lower in range(4):
                s = (m, n, a, b, lower)
                p = tuple(v & 15 for v in s[:4]) + (lower,)
                raw = dict(raw_successors(p, 4))
                for ell, t in raw_successors(s, 5):
                    assert tuple(v & 15 for v in t[:4]) + (t[4],) == raw[ell]
                    assert dict(raw_successors(twist(s), 5))[ell] == twist(t)
                    projected_checks += 1
    out = {"schema": "rule30.period4.twist-abstraction.v1", "heights": summaries,
           "minimal_failed_height": 5, "witness": witness,
           "projection_transition_checks": projected_checks,
           "scope": "SCC quotient exact through height four; collapsed-escape abstraction fails at five. Refined escape removes this witness, not every possible spurious path."}
    (HERE / "abstraction.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({"minimal_failed_height": 5, "witness": witness}), flush=True)


if __name__ == "__main__":
    main()
