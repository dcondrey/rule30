"""Check finite output fibers using only an ordering and pair-set closure.

No SCC discovery, product exploration, Rule 30 simulation, or cone solver
is used by this checker.
"""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "gap-set-automaton"
EXPECTED_HASH = "3777a3949b889d20aa0b632c53db3e5cadae35f52b99e4dd0d98d8e24655cdc0"
TOKEN_WORDS = {1: "A", 2: "B", 3: "AA", 4: "BA"}


def main() -> None:
    graph = SOURCE / "refined-graph-w24.npz"
    digest = hashlib.sha256(graph.read_bytes()).hexdigest()
    assert digest == EXPECTED_HASH
    previous = json.loads((SOURCE / "refinement-verification-w24.json").read_text())
    assert previous["graph_sha256"] == digest
    assert previous["refinement_report_sha256"] == hashlib.sha256(
        (SOURCE / "refined-w24.json").read_bytes()
    ).hexdigest()
    with np.load(graph) as data:
        edges = data["edges"].tolist()
    n = len(edges)
    assert previous["checked_product_edges"] == 4 * n
    path = HERE / "output_certificate.json"
    certificate = json.loads(path.read_text())
    assert certificate["source_graph_sha256"] == digest
    levels = certificate["nondecreasing_component_levels"]
    assert len(levels) == n and all(isinstance(x, int) and 0 <= x < n for x in levels)
    pairs = {tuple(pair) for pair in certificate["closed_off_diagonal_pairs"]}
    outgoing: dict[int, list[tuple[str, int]]] = {a: [] for a in range(n)}
    vertex_level = dict(enumerate(levels))
    ordering_checks = 0
    for a, row in enumerate(edges):
        assert len(row) == 4
        for gap, b in enumerate(row, 1):
            assert -1 <= b < n
            if b < 0:
                continue
            assert levels[b] >= levels[a]
            ordering_checks += 1
            if levels[b] != levels[a]:
                continue
            word = TOKEN_WORDS[gap]
            if len(word) == 1:
                outgoing[a].append((word, b))
            else:
                middle = n + 2 * a + gap - 3
                assert middle not in outgoing
                outgoing[a].append((word[0], middle))
                outgoing[middle] = [(word[1], b)]
                vertex_level[middle] = levels[a]

    forks = set()
    for row in outgoing.values():
        for i, (symbol, a) in enumerate(row):
            for other, b in row[i + 1:]:
                if symbol == other:
                    forks.add((a, b))

    def check_pair_set(candidate: set[tuple[int, int]]) -> int:
        assert forks <= candidate
        checked = 0
        for a, b in candidate:
            assert a != b and a in outgoing and b in outgoing
            assert vertex_level[a] == vertex_level[b]
            for symbol, c in outgoing[a]:
                for other, d in outgoing[b]:
                    if symbol == other:
                        assert (c, d) in candidate
                        checked += 1
        return checked

    successor_checks = check_pair_set(pairs)
    assert forks and pairs
    rejected = []
    for name, bad in (("empty", set()), ("contains_diagonal", pairs | {(0, 0)})):
        try:
            check_pair_set(bad)
        except AssertionError:
            rejected.append(name)
        else:
            raise AssertionError(f"Invalid pair certificate accepted: {name}")
    sizes = Counter(vertex_level.values())
    maximum = max(sizes.values())
    result = {
        "status": "passed",
        "source_graph_sha256": digest,
        "component_ordering_checks": ordering_checks,
        "same_output_forks_covered": len(forks),
        "closed_off_diagonal_pairs": len(pairs),
        "synchronized_successor_checks": successor_checks,
        "largest_expanded_component": maximum,
        "fiber_bound_within_any_one_component": maximum ** 2,
        "negative_controls_rejected": rejected,
        "certificate_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_transition_and_UNSAT_checks_rerun": False,
        "prize_problem_solved": False,
    }
    (HERE / "output_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
