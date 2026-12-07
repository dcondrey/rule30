from __future__ import annotations

import argparse
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "escape_audit_certificate.json"
WIDTH = 11
LIMIT = 8
MASK = (1 << WIDTH) - 1


def block(value):
    for boundary in (0, 0, 1, 1):
        value = ((value << 1) | boundary) ^ (value | (value >> 1))
    return value


def projected_graph():
    graph = {s: set() for s in range(MASK + 1) if s & 3}
    births = set()
    for initial in range(1 << (WIDTH + 4)):
        if not initial & 3:
            continue
        source, target = initial & MASK, block(initial) & MASK
        assert target & 3
        graph[source].add(target)
        if not source & 1 and target & 1:
            births.add(target)
    return graph, births


def return_graph(graph, births, limit):
    result = {s: set() for s in births}
    for source in births:
        layer = {(source, 0)}
        for gap in range(1, limit + 1):
            following = set()
            for state, death in layer:
                for target in graph[state]:
                    if not state & 1 and target & 1:
                        result[source].add((target, gap, death))
                    else:
                        following.add(
                            (target, gap if state & 1 and not target & 1 else death)
                        )
            layer = following
    return result


def components(graph):
    numbers, low, stack, active, result = {}, {}, [], set(), []

    def visit(source):
        numbers[source] = low[source] = len(numbers)
        stack.append(source)
        active.add(source)
        for target, _, _ in sorted(graph[source]):
            if target not in numbers:
                visit(target)
                low[source] = min(low[source], low[target])
            elif target in active:
                low[source] = min(low[source], numbers[target])
        if low[source] == numbers[source]:
            group = []
            while True:
                target = stack.pop()
                active.remove(target)
                group.append(target)
                if target == source:
                    break
            result.append(sorted(group))

    for source in sorted(graph):
        if source not in numbers:
            visit(source)
    return sorted(result)


def generate():
    graph, births = projected_graph()
    returns = return_graph(graph, births, LIMIT)
    groups = components(returns)
    membership = {s: i for i, group in enumerate(groups) for s in group}
    outgoing = [set() for _ in groups]
    labels = [set() for _ in groups]
    for source, edges in returns.items():
        i = membership[source]
        for target, gap, death in edges:
            j = membership[target]
            if i == j:
                labels[i].add((gap, death))
            else:
                outgoing[i].add(j)
    ranks = {}

    def rank(i):
        if i not in ranks:
            ranks[i] = max((rank(j) + 1 for j in outgoing[i]), default=0)
        return ranks[i]

    for i in range(len(groups)):
        rank(i)
        assert len(labels[i]) <= 1
    data = {
        "width": WIDTH,
        "maximum_gap": LIMIT,
        "birth_prefixes": sorted(births),
        "return_edges": sorted(
            [s, t, g, d] for s, edges in returns.items() for t, g, d in edges
        ),
        "components": [
            {"states": group, "rank": ranks[i], "internal_labels": sorted(labels[i])}
            for i, group in enumerate(groups)
        ],
        "scope": "All right half-lines under 0011, conditional on infinitely many births and eventually gaps <= 8; no finite-strip realizability converse",
    }
    CERTIFICATE.write_text(json.dumps(data, indent=2) + "\n")
    return data


def independent_graph():
    graph = {s: set() for s in range(2048) if s % 4 != 0}
    births = set()
    for initial in range(32768):
        row = [(initial >> j) & 1 for j in range(15)]
        if row[0] == row[1] == 0:
            continue
        for boundary in (0, 0, 1, 1):
            row = [
                (boundary if j == 0 else row[j - 1]) ^ (row[j] | row[j + 1])
                for j in range(len(row) - 1)
            ]
        source = initial % 2048
        target = sum(bit << j for j, bit in enumerate(row))
        assert target in graph
        graph[source].add(target)
        if source % 2 == 0 and target % 2 == 1:
            births.add(target)
    return graph, births


def independent_returns(graph, births, limit):
    edges = set()
    for source in births:
        for gap in range(2, limit + 1):
            for death in range(1, gap):
                reachable = {source}
                for time in range(1, gap + 1):
                    head = int(time < death or time == gap)
                    reachable = {
                        target
                        for state in reachable
                        for target in graph[state]
                        if target % 2 == head
                    }
                edges.update((source, target, gap, death) for target in reachable)
    return edges


def verify(data):
    assert (data["width"], data["maximum_gap"]) == (11, 8)
    graph, births = independent_graph()
    assert len(births) == 105
    assert births == set(data["birth_prefixes"])
    assert all(s % 8 == 7 for s in births)
    expected = independent_returns(graph, births, 8)
    supplied = [tuple(edge) for edge in data["return_edges"]]
    assert len(supplied) == len(set(supplied))
    assert set(supplied) == expected
    membership = {}
    for i, group in enumerate(data["components"]):
        assert isinstance(group["rank"], int) and group["rank"] >= 0
        assert len(group["internal_labels"]) <= 1
        for state in group["states"]:
            assert state not in membership
            membership[state] = i
    assert set(membership) == births
    observed = [set() for _ in data["components"]]
    for source, target, gap, death in expected:
        i, j = membership[source], membership[target]
        if i == j:
            observed[i].add((gap, death))
        else:
            assert data["components"][i]["rank"] > data["components"][j]["rank"]
    for group, labels in zip(data["components"], observed):
        assert labels == {tuple(label) for label in group["internal_labels"]}
        assert labels <= {(7, 2), (8, 7)}

    short = {s: set() for s in births}
    for source, target, gap, death in expected:
        if gap <= 6:
            assert gap in (4, 6)
            short[source].add((target, gap))
    pairs = [
        (s, t, u, g, h)
        for s, edges in short.items()
        for t, g in edges
        for u, h in short[t]
    ]
    assert pairs and all((g, h) == (6, 6) for s, t, u, g, h in pairs)
    assert all(not short[u] for s, t, u, g, h in pairs)
    cyclic = [group for group in data["components"] if group["internal_labels"]]
    return {
        "local_assignments": 32768,
        "A0_assignments": 24576,
        "birth_prefixes": len(births),
        "return_edges": len(expected),
        "components": len(data["components"]),
        "cyclic_components": cyclic,
        "maximum_component_rank": max(g["rank"] for g in data["components"]),
        "short_return_edges": sum(map(len, short.values())),
        "short_return_pairs": len(pairs),
        "all_onset_exclusion": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data = json.loads(CERTIFICATE.read_text()) if args.verify else generate()
    print(json.dumps(verify(data), indent=2))
