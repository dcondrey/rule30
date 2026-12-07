"""Check every inequality of the same-output disagreement rank directly.

The checker imports no builder and performs no component search, rank
iteration, Rule 30 simulation, or cone/SAT check. Singleton levels have
one original vertex, so their sole ordered pair has rank and cost zero.
"""

from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "gap-set-automaton"
GRAPH_HASH = "3777a3949b889d20aa0b632c53db3e5cadae35f52b99e4dd0d98d8e24655cdc0"
WORDS = {1: "A", 2: "B", 3: "AA", 4: "BA"}


def main() -> None:
    graph_file = SOURCE / "refined-graph-w24.npz"
    assert hashlib.sha256(graph_file.read_bytes()).hexdigest() == GRAPH_HASH
    prior = json.loads((SOURCE / "refinement-verification-w24.json").read_text())
    assert prior["graph_sha256"] == GRAPH_HASH
    assert prior["refinement_report_sha256"] == hashlib.sha256(
        (SOURCE / "refined-w24.json").read_bytes()
    ).hexdigest()
    with np.load(graph_file) as data:
        graph = data["edges"].tolist()
    n = len(graph)
    assert prior["checked_product_edges"] == 4 * n
    certificate_file = HERE / "period_rank.npz"
    with np.load(certificate_file) as data:
        certificate = {key: data[key].copy() for key in data.files}
    levels = certificate["levels"].tolist()
    assert len(levels) == n
    assert all(isinstance(level, int) and 0 <= level < n for level in levels)

    groups: dict[int, set[int]] = defaultdict(set)
    arcs: dict[int, list[tuple[int, str, int]]] = defaultdict(list)
    for a, level in enumerate(levels):
        groups[level].add(a)
    ordered_edges = 0
    for a, row in enumerate(graph):
        assert len(row) == 4
        for gap, b in enumerate(row, 1):
            assert -1 <= b < n
            if b == -1:
                continue
            assert levels[a] <= levels[b]
            ordered_edges += 1
            if levels[a] != levels[b]:
                continue
            level = levels[a]
            word = WORDS[gap]
            if len(word) == 1:
                arcs[level].append((a, word, b))
            else:
                middle = n + 2 * a + gap - 3
                assert middle not in groups[level]
                groups[level].add(middle)
                arcs[level].extend(((a, word[0], middle), (middle, word[1], b)))

    expected_keys = {"levels"}
    for level, vertices in groups.items():
        if len(vertices) > 1:
            expected_keys.update((f"vertices_{level}", f"rank_{level}"))
    assert set(certificate) == expected_keys

    def check_level(level: int, rank: np.ndarray) -> int:
        vertices = sorted(groups[level])
        m = len(vertices)
        assert rank.shape == (m, m)
        assert np.issubdtype(rank.dtype, np.integer)
        assert np.all((0 <= rank) & (rank <= 4))
        rank = rank.astype(np.int16)
        marker = np.array([v < n for v in vertices])
        cost = (marker[:, None] != marker[None, :]).astype(np.int16)
        assert np.all(rank >= cost)
        index = {v: i for i, v in enumerate(vertices)}
        checked = 0
        for letter in ("A", "B"):
            edges = [(index[a], index[b]) for a, s, b in arcs[level] if s == letter]
            # One matrix compares every left edge with every right edge
            # of the same token. This is independent of the builder's
            # flattened product graph and its value-iteration algorithm.
            starts = np.array([a for a, _ in edges], dtype=np.intp)
            ends = np.array([b for _, b in edges], dtype=np.intp)
            before = np.ix_(starts, starts)
            after = np.ix_(ends, ends)
            assert np.all(rank[before] >= cost[before] + rank[after])
            checked += len(edges) ** 2
        return checked

    inequalities = 0
    pairs = 0
    summaries = []
    for level, vertex_set in sorted(groups.items()):
        vertices = sorted(vertex_set)
        m = len(vertices)
        if m == 1:
            assert vertices[0] < n
            assert all(a == b == vertices[0] for a, _, b in arcs[level])
            rank = np.zeros((1, 1), dtype=np.int16)
        else:
            assert certificate[f"vertices_{level}"].tolist() == vertices
            rank = certificate[f"rank_{level}"]
        count = check_level(level, rank)
        pairs += m * m
        inequalities += count
        if m > 1:
            summaries.append({"level": level, "vertices": m,
                              "maximum_rank": int(rank.max()),
                              "edge_inequalities": count})

    # A zero rank fails at marked pairs. A lowered entry of value >= 2
    # still dominates its local cost, so its rejection tests an edge.
    target_level = next(item["level"] for item in summaries if item["maximum_rank"] == 4)
    good = certificate[f"rank_{target_level}"]
    lowered = good.copy()
    first = tuple(np.argwhere(good >= 2)[0])
    lowered[first] -= 1
    rejected = []
    for name, bad in (("all_zero", np.zeros_like(good)), ("lowered_nonlocal_rank", lowered)):
        try:
            check_level(target_level, bad)
        except AssertionError:
            rejected.append(name)
        else:
            raise AssertionError(f"Invalid rank accepted: {name}")

    report = {
        "status": "passed",
        "source_graph_sha256": GRAPH_HASH,
        "component_ordering_checks": ordered_edges,
        "expanded_levels": len(groups),
        "expanded_vertices": sum(map(len, groups.values())),
        "ordered_pair_cost_checks": pairs,
        "matching_token_edge_inequalities": inequalities,
        "maximum_total_marker_disagreements_within_one_level": 4,
        "nontrivial_levels": summaries,
        "negative_controls_rejected": rejected,
        "certificate_sha256": hashlib.sha256(certificate_file.read_bytes()).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_transition_and_UNSAT_checks_rerun": False,
        "prize_problem_solved": False,
    }
    (HERE / "period_rank_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
