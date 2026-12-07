"""Exact two-step compatibility in the positive zero/double component."""

from __future__ import annotations

from collections import deque
import json
from pathlib import Path
import sys

from defect_rank import assemble, core_step, inverse_prefix, normalize
from first_double_guard import SELECTORS
from quiet_returns import ranks
from verify import numbered_rows
from zero_change_kernel import cyclic_components, graph
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "zero-double-pair-certificate.json"
MASK = (1 << 18) - 1


def complete_graph() -> dict[int, tuple[int, ...]]:
    edges = {p: set(qs) for p, qs in graph(18).items()}
    for p in SELECTORS:
        for tail in range(1 << 18):
            change, child = core_step(p | (tail << 18))
            assert change == 2
            if child & MASK in edges:
                edges[p].add(child & MASK)
    return {p: tuple(sorted(qs)) for p, qs in edges.items()}


def quotient_rank(edges, components):
    bags = {p: i for i, c in enumerate(components) for p in c}
    groups = {p: ("c", bags[p]) if p in bags else ("p", p) for p in edges}
    quotient = {g: set() for g in groups.values()}
    for p, qs in edges.items():
        quotient[groups[p]].update(groups[q] for q in qs if groups[q] != groups[p])
    values = ranks(quotient)
    return {p: values[groups[p]] for p in edges}


def predecessor_cones(target: int, width: int, change: int) -> tuple[int, ...]:
    physical = assemble(change + 1, target)
    size = width + 7 * (change + 1)
    cones = inverse_prefix(physical, size)
    assert cones == inverse_prefix(physical, size, independent=True)
    result = []
    for raw in cones:
        layers, parent = normalize(raw)
        if layers != 1:
            continue
        actual, child = core_step(parent)
        assert actual == change and child & ((1 << width) - 1) == target
        result.append(parent)
    return tuple(result)


def joint_triples(component: tuple[int, ...]) -> list[dict]:
    allowed = set(component)
    changes = {p: core_step(p)[0] for p in component}
    assert set(changes.values()) <= {0, 2}
    for p in component:
        row = list(numbered_rows(assemble(1, p), 4, DRIVE))[-1]
        layers, _ = normalize(sum(bit << j for j, bit in enumerate(row)))
        assert layers - 1 == changes[p]
    last = {}
    for r in component:
        for change in (0, 2):
            for parent in predecessor_cones(r, 18, change):
                q = parent & MASK
                if q in allowed and changes[q] == change:
                    last.setdefault((q, r), set()).add(parent)
    initial = {(p, q, r): set() for p in component for q in component for r in component}
    for (q, r), targets in last.items():
        width = 22 + 7 * changes[q]
        for target in targets:
            for change in (0, 2):
                for parent in predecessor_cones(target, width, change):
                    p = parent & MASK
                    if p in allowed and changes[p] == change:
                        initial[p, q, r].add(parent)
    triples = []
    for (p, q, r), sources in sorted(initial.items()):
        if sources:
            source = min(sources)
            d, middle = core_step(source)
            e, last_core = core_step(middle)
            assert (d, e) == (changes[p], changes[q])
            assert (source & MASK, middle & MASK, last_core & MASK) == (p, q, r)
            rows = list(numbered_rows(source, 8, DRIVE))
            at_four = normalize(sum(bit << j for j, bit in enumerate(rows[4])))
            at_eight = normalize(sum(bit << j for j, bit in enumerate(rows[8])))
            assert at_four == (d, middle) and at_eight == (d + e, last_core)
        triples.append({"heads": [p, q, r], "changes": [changes[p], changes[q]],
                        "source_core_cells": 26 + 7 * (changes[p] + changes[q]),
                        "initial_prefixes": sorted(sources)})
    return triples


def pair_graph(component, triples):
    pairs = [(p, q) for p in component for q in component]
    index = {pair: j for j, pair in enumerate(pairs)}
    edges = {j: set() for j in range(len(pairs))}
    for triple in triples:
        if triple["initial_prefixes"]:
            p, q, r = triple["heads"]
            edges[index[p, q]].add(index[q, r])
    return pairs, {p: tuple(sorted(qs)) for p, qs in edges.items()}


def produce() -> dict:
    edges = complete_graph()
    components = cyclic_components(edges)
    positive = [c for c in components if set(c) & SELECTORS]
    assert len(positive) == 1 and len(positive[0]) == 8
    component = positive[0]
    triples = joint_triples(component)
    pairs, pair_edges = pair_graph(component, triples)
    pair_components = cyclic_components(pair_edges)
    bad = [c for c in pair_components if any(pairs[j][1] in SELECTORS for j in c)]
    report = {"substance": "complete finite triple classification; rank verification pending",
              "positive_component": list(component), "triples": triples,
              "nonempty_triples": sum(bool(t["initial_prefixes"]) for t in triples),
              "pair_vertices": len(pairs), "pair_edges": sum(map(len, pair_edges.values())),
              "pair_cyclic_component_sizes": [len(c) for c in pair_components],
              "positive_pair_components": len(bad)}
    if bad:
        bag = set(bad[0])
        start = min(j for j in bag if pairs[j][1] in SELECTORS)
        first = min(set(pair_edges[start]) & bag)
        parent = {first: None}
        queue = deque([first])
        while start not in parent:
            p = queue.popleft()
            for q in pair_edges[p]:
                if q in bag and q not in parent:
                    parent[q] = p
                    queue.append(q)
        route = []
        p = start
        while p is not None:
            route.append(p)
            p = parent[p]
        route.reverse()
        report["positive_pair_cycle"] = [list(pairs[j]) for j in [start] + route]
    else:
        table = quotient_rank(pair_edges, pair_components)
        report["pair_rank"] = [[*pair, table[j]] for j, pair in enumerate(pairs)]
        report["maximum_pair_rank"] = max(table.values())
        outer = quotient_rank(edges, components)
        report["outer_rank"] = [[p, outer[p]] for p in sorted(outer)]
        report["maximum_outer_rank"] = max(outer.values())
    CERTIFICATE.write_text(json.dumps(report, indent=2) + "\n")
    return report


def verify_local(saved: dict | None = None) -> dict:
    if saved is None:
        saved = json.loads(CERTIFICATE.read_text())
    component = tuple(saved["positive_component"])
    assert len(component) == len(set(component)) == 8
    assert all(p & 3 == 2 and p & 127 != 2 and p & 16383 not in cap_states() for p in component)
    triples = joint_triples(component)
    assert triples == saved["triples"] and len(triples) == 512, "triple classification mismatch"
    pairs, edges = pair_graph(component, triples)
    assert saved["nonempty_triples"] == sum(bool(t["initial_prefixes"]) for t in triples)
    assert saved["pair_edges"] == sum(map(len, edges.values()))
    if not saved["positive_pair_components"]:
        table = {(p, q): value for p, q, value in saved["pair_rank"]}
        assert set(table) == set(pairs)
        assert all(type(value) is int and 1 <= value <= 64 for value in table.values())
        assert saved["maximum_pair_rank"] == max(table.values())
        for j, qs in edges.items():
            for k in qs:
                drop = int(pairs[j][1] in SELECTORS)
                assert table[pairs[k]] <= table[pairs[j]] - drop
    else:
        route = [tuple(pair) for pair in saved["positive_pair_cycle"]]
        assert route[0] == route[-1]
        index = {pair: j for j, pair in enumerate(pairs)}
        assert all(index[q] in edges[index[p]] for p, q in zip(route, route[1:]))
        assert any(p[1] in SELECTORS for p in route[:-1])
    return {"triples": 512, "nonempty_triples": saved["nonempty_triples"],
            "pair_edges": saved["pair_edges"],
            "positive_pair_components": saved["positive_pair_components"]}


if __name__ == "__main__":
    report = produce() if sys.argv[1:] == ["--produce"] else verify_local()
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("triples", "pair_rank", "outer_rank")}))
