"""Check supplied inequalities directly, without SCC or reachability algorithms."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "gap-set-automaton"
EXPECTED_HASH = "5ab78c8f4bad28536415afaca8b7b7cf635c26450f06fa510c2c5b3f79d19f4c"


def main() -> None:
    graph = SOURCE / "graph-w24.npz"
    digest = hashlib.sha256(graph.read_bytes()).hexdigest()
    assert digest == EXPECTED_HASH
    with np.load(graph) as data:
        edges = data["edges"].tolist()
    n = len(edges)
    cert_file = HERE / "certificate.json"
    cert = json.loads(cert_file.read_text())
    assert cert["source_graph_sha256"] == digest
    origin = cert["universe_state"]
    source_report = json.loads((SOURCE / "results-w24.json").read_text())
    assert origin == source_report["seed_ids"]["universe"]
    ranks = cert["gap3_rank"]
    heights = cert["finite_continuation_height"]
    assert len(ranks) == len(heights) == n
    assert all(isinstance(v, int) and v >= 0 for v in ranks + heights)
    assert max(ranks) == ranks[origin] == 7
    checks = 0
    for a, row in enumerate(edges):
        assert len(row) == 4 and all(-1 <= b < n for b in row)
        for slot, cost in ((0, 0), (2, 1)):
            b = row[slot]
            if b >= 0:
                assert ranks[a] >= cost + ranks[b]
                checks += 1
                if heights[a] > 0:
                    assert 0 < heights[b] < heights[a]
        if heights[a] == 0:
            assert any(row[slot] >= 0 and heights[row[slot]] == 0 for slot in (0, 2))

    # Check three individual transitions of sets, then an inductive invariant.
    recorded = cert["viable_frontiers_through_three_gaps"]
    assert len(recorded) == 4 and recorded[0] == [origin] and heights[origin] == 0
    for before, after in zip(recorded, recorded[1:]):
        expected = set()
        for a in before:
            for slot in (0, 2):
                b = edges[a][slot]
                if b >= 0 and heights[b] == 0:
                    expected.add(b)
        assert set(after) == expected
    safe = set(cert["safe_after_three_gaps"])
    assert set(recorded[-1]) <= safe
    for a in safe:
        assert heights[a] == 0
        for slot in (0, 2):
            b = edges[a][slot]
            if b >= 0 and heights[b] == 0:
                assert slot == 0 and b in safe

    # A zero rank cannot certify the same graph. Adding the initial universe
    # to the safe set must fail the "no viable gap 3" condition.
    wrong_rank_rejections = sum(row[2] >= 0 for row in edges)
    assert wrong_rank_rejections > 0
    initial_three = edges[origin][2]
    assert initial_three >= 0 and heights[initial_three] == 0

    result = {
        "status": "passed",
        "checked_rank_inequalities": checks,
        "finite_path_gap3_bound_from_universe": ranks[origin],
        "all_infinite_paths_have_gap_one_from_index": 3,
        "safe_set_size": len(safe),
        "zero_rank_negative_control_rejected_edges": wrong_rank_rejections,
        "adding_universe_to_safe_set_rejected": True,
        "certificate_sha256": hashlib.sha256(cert_file.read_bytes()).hexdigest(),
        "source_graph_sha256": digest,
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_rule_transition_checks_rerun": False,
        "prize_problem_solved": False,
    }
    (HERE / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
