"""Certify finite output fibers in recurrent components of an existing graph."""

from __future__ import annotations

from collections import Counter, defaultdict, deque
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "gap-set-automaton"
EXPECTED_HASH = "3777a3949b889d20aa0b632c53db3e5cadae35f52b99e4dd0d98d8e24655cdc0"


def main() -> None:
    graph = SOURCE / "refined-graph-w24.npz"
    digest = hashlib.sha256(graph.read_bytes()).hexdigest()
    assert digest == EXPECTED_HASH
    old = json.loads((SOURCE / "refinement-verification-w24.json").read_text())
    assert old["graph_sha256"] == digest and old["all_states_reachable"]
    with np.load(graph) as data:
        edges = data["edges"].astype(int)
    n = len(edges)
    assert old["checked_product_edges"] == 4 * n

    rows = np.repeat(np.arange(n), 4)
    cols = edges.ravel()
    valid = cols >= 0
    nc, labels = connected_components(
        csr_matrix((np.ones(valid.sum(), dtype=np.uint8),
                    (rows[valid], cols[valid])), shape=(n, n)),
        directed=True, connection="strong",
    )
    condensation = [set() for _ in range(nc)]
    indegree = [0] * nc
    for a, row in enumerate(edges):
        u = int(labels[a])
        for raw_b in row:
            b = int(raw_b)
            if b < 0:
                continue
            v = int(labels[b])
            if u != v and v not in condensation[u]:
                condensation[u].add(v)
                indegree[v] += 1
    queue = deque(i for i, degree in enumerate(indegree) if degree == 0)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in sorted(condensation[u]):
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    assert len(order) == nc
    numbering = {label: i for i, label in enumerate(order)}
    levels = [numbering[int(label)] for label in labels]

    # Internal edges only. Every infinite path eventually stays at one level.
    adjacency: dict[int, list[tuple[str, int]]] = defaultdict(list)
    expanded_levels = {a: levels[a] for a in range(n)}
    for a, row in enumerate(edges):
        for g, raw_b in enumerate(row, 1):
            b = int(raw_b)
            if b < 0 or levels[a] != levels[b]:
                continue
            token = "A" if g in (1, 3) else "B"
            if g < 3:
                adjacency[a].append((token, b))
            else:
                middle = n + 2 * a + g - 3
                expanded_levels[middle] = levels[a]
                adjacency[a].append((token, middle))
                adjacency[middle].append(("A", b))

    forks = set()
    for outgoing in list(adjacency.values()):
        for i, (token, a) in enumerate(outgoing):
            for other, b in outgoing[i + 1:]:
                if token == other:
                    forks.add((a, b))
    pairs = set(forks)
    queue = deque(sorted(forks))
    while queue:
        a, b = queue.popleft()
        assert a != b, "An equal-output fork has merged."
        for token, c in adjacency[a]:
            for other, d in adjacency[b]:
                if token == other and (c, d) not in pairs:
                    pairs.add((c, d))
                    queue.append((c, d))
    sizes = Counter(expanded_levels.values())
    certificate = {
        "source_graph_sha256": digest,
        "nondecreasing_component_levels": levels,
        "closed_off_diagonal_pairs": sorted(pairs),
    }
    target = HERE / "output_certificate.json"
    target.write_text(json.dumps(certificate, separators=(",", ":")) + "\n")
    result = {
        "status": "constructed; requires independent checking",
        "source_graph_sha256": digest,
        "original_states": n,
        "component_count": nc,
        "expanded_vertices": len(expanded_levels),
        "largest_expanded_component": max(sizes.values()),
        "same_output_forks": len(forks),
        "closed_pairs": len(pairs),
        "certificate_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / "output_construction.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
