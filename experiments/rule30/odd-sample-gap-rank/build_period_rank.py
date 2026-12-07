"""Build a bounded disagreement rank on an existing graph's token products.

No Rule 30 simulation, strip construction, or SAT search is performed.
"""

from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
GRAPH = HERE.parent / "gap-set-automaton/refined-graph-w24.npz"
GRAPH_HASH = "3777a3949b889d20aa0b632c53db3e5cadae35f52b99e4dd0d98d8e24655cdc0"
LEVEL_SOURCE_HASH = "7f4e796e703897d3e6c1474404281a564de53caeffe9c03597c1a7844d91b2c0"


def main() -> None:
    assert hashlib.sha256(GRAPH.read_bytes()).hexdigest() == GRAPH_HASH
    level_file = HERE / "output_certificate.json"
    assert hashlib.sha256(level_file.read_bytes()).hexdigest() == LEVEL_SOURCE_HASH
    old = json.loads(level_file.read_text())
    levels = old["nondecreasing_component_levels"]
    with np.load(GRAPH) as data:
        edges = data["edges"].astype(int)
    n = len(edges)
    groups: dict[int, list[int]] = defaultdict(list)
    outgoing: dict[int, list[tuple[int, int]]] = defaultdict(list)
    for a, level in enumerate(levels):
        groups[level].append(a)
    for a, row in enumerate(edges):
        for gap, raw_b in enumerate(row, 1):
            b = int(raw_b)
            if b < 0 or levels[a] != levels[b]:
                continue
            token = int(gap in (2, 4))
            if gap < 3:
                outgoing[a].append((token, b))
            else:
                middle = n + 2 * a + gap - 3
                outgoing[a].append((token, middle))
                outgoing[middle].append((0, b))
                groups[levels[a]].append(middle)

    arrays = {"levels": np.array(levels, dtype=np.int32)}
    summaries = []
    for level, raw_vertices in sorted(groups.items()):
        vertices = sorted(raw_vertices)
        m = len(vertices)
        if m == 1:
            assert vertices[0] < n
            continue  # The sole pair has equal output markers and rank zero.
        index = {v: i for i, v in enumerate(vertices)}
        by_token: list[list[tuple[int, int]]] = [[], []]
        for v in vertices:
            for token, w in outgoing[v]:
                by_token[token].append((index[v], index[w]))
        rows, cols = [], []
        for token_edges in by_token:
            if not token_edges:
                continue
            e = np.array(token_edges, dtype=np.int32)
            h = len(e)
            rows.append(np.repeat(e[:, 0], h) * m + np.tile(e[:, 0], h))
            cols.append(np.repeat(e[:, 1], h) * m + np.tile(e[:, 1], h))
        source = np.concatenate(rows)
        target = np.concatenate(cols)
        marker = np.array([v < n for v in vertices])
        cost = (np.repeat(marker, m) != np.tile(marker, m)).astype(np.int16)
        rank = cost.copy()
        for iteration in range(10000):
            updated = rank.copy()
            np.maximum.at(updated, source, rank[target] + cost[source])
            if np.array_equal(updated, rank):
                break
            rank = updated
            assert rank.max() < 10000, "No small bounded rank constructed."
        else:
            raise AssertionError("Rank construction did not stabilize.")
        assert rank.max() <= 4
        arrays[f"vertices_{level}"] = np.array(vertices, dtype=np.int32)
        arrays[f"rank_{level}"] = rank.reshape(m, m).astype(np.uint8)
        summaries.append({
            "level": level,
            "vertices": m,
            "ordered_pairs": m * m,
            "matching_token_edges": len(source),
            "maximum_rank": int(rank.max()),
            "rank_histogram": np.bincount(rank).tolist(),
            "value_iterations": iteration,
        })
    certificate = HERE / "period_rank.npz"
    np.savez_compressed(certificate, **arrays)
    report = {
        "status": "constructed; requires independent checking",
        "source_graph_sha256": GRAPH_HASH,
        "level_source_sha256": LEVEL_SOURCE_HASH,
        "groups_with_explicit_rank": summaries,
        "singleton_groups_with_implicit_zero_rank": sum(
            len(vertices) == 1 for vertices in groups.values()
        ),
        "certificate_sha256": hashlib.sha256(certificate.read_bytes()).hexdigest(),
        "certificate_bytes": certificate.stat().st_size,
        "builder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_rule_checks_rerun": False,
    }
    (HERE / "period_rank_construction.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
