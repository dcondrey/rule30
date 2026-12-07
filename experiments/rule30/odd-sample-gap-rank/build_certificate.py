"""Extract a new rank certificate from the existing, verified gap graph.

No Rule 30 evolution or strip transition construction is performed.
"""

from __future__ import annotations

from collections import Counter, deque
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "gap-set-automaton"
EXPECTED_HASH = "5ab78c8f4bad28536415afaca8b7b7cf635c26450f06fa510c2c5b3f79d19f4c"


def main() -> None:
    path = SOURCE / "graph-w24.npz"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest == EXPECTED_HASH
    provenance = json.loads((SOURCE / "verification-w24.json").read_text())
    assert provenance["closed"] and provenance["graph_sha256"] == digest
    with np.load(path) as data:
        edges = data["edges"].astype(int)
    n = len(edges)
    assert provenance["checked_edges"] == 4 * n
    report = json.loads((SOURCE / "results-w24.json").read_text())
    assert report["closed"] and report["discovered"] == n
    origin = report["seed_ids"]["universe"]

    # Edge slots 0 and 2 represent zero gaps 1 and 3.
    restricted = edges[:, [0, 2]]
    rows = np.repeat(np.arange(n), 2)
    cols = restricted.ravel()
    valid = cols >= 0
    nc, labels = connected_components(
        csr_matrix((np.ones(valid.sum(), dtype=np.uint8),
                    (rows[valid], cols[valid])), shape=(n, n)),
        directed=True, connection="strong",
    )
    adjacency: list[dict[int, int]] = [{} for _ in range(nc)]
    indegree = [0] * nc
    for a in range(n):
        for j, weight in ((0, 0), (1, 1)):
            b = int(restricted[a, j])
            if b < 0:
                continue
            u, v = int(labels[a]), int(labels[b])
            if u == v:
                assert weight == 0, "A recurrent gap 3 prevents this rank."
                continue
            if v not in adjacency[u]:
                indegree[v] += 1
            adjacency[u][v] = max(adjacency[u].get(v, 0), weight)
    queue = deque(i for i, degree in enumerate(indegree) if not degree)
    order = []
    while queue:
        u = queue.popleft()
        order.append(u)
        for v in adjacency[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                queue.append(v)
    assert len(order) == nc
    component_rank = [0] * nc
    for u in reversed(order):
        component_rank[u] = max(
            [weight + component_rank[v] for v, weight in adjacency[u].items()] + [0]
        )
    ranks = [component_rank[int(label)] for label in labels]

    # Positive heights certify finite extinction in the restricted graph.
    # Height zero is the candidate set of states with infinite continuation.
    predecessors: list[list[int]] = [[] for _ in range(n)]
    remaining = [0] * n
    for a in range(n):
        for raw_b in restricted[a]:
            b = int(raw_b)
            if b >= 0:
                predecessors[b].append(a)
                remaining[a] += 1
    queue = deque(i for i, degree in enumerate(remaining) if degree == 0)
    death_height = [0] * n
    while queue:
        b = queue.popleft()
        death_height[b] = 1 + max(
            [death_height[int(c)] for c in restricted[b] if c >= 0] + [0]
        )
        for a in predecessors[b]:
            remaining[a] -= 1
            if remaining[a] == 0:
                queue.append(a)

    def viable_successors(a: int) -> set[int]:
        return {int(b) for b in restricted[a] if b >= 0 and death_height[int(b)] == 0}

    frontier = {origin}
    frontiers = [sorted(frontier)]
    for _ in range(3):
        frontier = {b for a in frontier for b in viable_successors(a)}
        frontiers.append(sorted(frontier))
    safe = set(frontier)
    queue = deque(frontier)
    while queue:
        a = queue.popleft()
        for b in viable_successors(a):
            if b not in safe:
                safe.add(b)
                queue.append(b)
    assert all(edges[a, 2] < 0 or death_height[int(edges[a, 2])] > 0 for a in safe)

    certificate = {
        "source_graph_sha256": digest,
        "universe_state": origin,
        "gap3_rank": ranks,
        "finite_continuation_height": death_height,
        "viable_frontiers_through_three_gaps": frontiers,
        "safe_after_three_gaps": sorted(safe),
    }
    dest = HERE / "certificate.json"
    dest.write_text(json.dumps(certificate, separators=(",", ":")) + "\n")
    result = {
        "status": "constructed; requires the independent checker",
        "source_graph_sha256": digest,
        "source_states": n,
        "source_edges_previously_verified": provenance["checked_edges"],
        "maximum_rank": max(ranks),
        "universe_rank": ranks[origin],
        "rank_histogram": dict(sorted(Counter(ranks).items())),
        "infinite_continuation_states": death_height.count(0),
        "maximum_finite_continuation_height": max(death_height),
        "frontiers_through_three_gaps": frontiers,
        "safe_set_size": len(safe),
        "certificate_sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
        "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    (HERE / "construction.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
