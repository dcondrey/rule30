from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from pathlib import Path

from verify_coverage import TABLE, reject
from verify_left_rank import sig, left_step

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def predecessors(row):
    width = row.bit_length()
    out = []
    for center in (0, 1):
        for near in (0, 1):
            previous = [center, near]
            for j in range(width + 1):
                observed = row >> j & 1
                candidates = [far for far in (0, 1) if TABLE[4 * far + 2 * previous[-1] + previous[-2]] == observed]
                assert len(candidates) == 1
                previous.append(candidates[0])
            if previous[width:] != [0] * 3:
                continue
            value = sum(bit << j for j, bit in enumerate(previous[1:width]))
            if value.bit_length() != width - 1:
                continue
            assert left_step(value, center) == row
            out.append((value, center))
    return out


def control(data):
    target = int(data["target_hex"], 16)
    assert target > 0 and target.bit_length() == data["width"]
    if "dual" in data:
        assert sig(tuple(reversed(data["dual"]))) == target
    else:
        assert sig(tuple(data["core"])) == target
    if data["free_origin_reachable"]:
        assert data["search_complete_for_unreachability"] is False
        assert "left_rows_hex" in data and "center_history" in data
        rows = [int(x, 16) for x in data["left_rows_hex"]]
        history = data["center_history"]
        assert len(history) == data["width"] and history[0] == 1
        assert len(rows) == len(history) + 1 and rows[0] == 0 and rows[-1] == target
        for t, c in enumerate(history):
            assert c in (0, 1) and rows[t + 1] == left_step(rows[t], c)
            assert rows[t + 1].bit_length() == t + 1
        return len(rows)
    assert data["free_origin_reachable"] is False and data["search_complete_for_unreachability"] is True
    graph = {int(row, 16): [(int(prev, 16), c) for prev, c in choices] for row, choices in data["graph"]}
    assert len(graph) == len(data["graph"]) and target in graph and 0 not in graph
    reached, todo = {target}, deque([target])
    while todo:
        row = todo.popleft()
        actual = predecessors(row)
        assert graph[row] == actual
        for previous, c in actual:
            assert previous in graph and previous > 0 and previous.bit_length() == row.bit_length() - 1
            if previous not in reached:
                reached.add(previous)
                todo.append(previous)
    assert reached == graph.keys()
    return len(graph)


def scope(data):
    assert data["width_predecessor_descent_proved"] is True
    assert data["free_histories_are_actual_singleton_histories"] is False
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert TABLE[0] == 0 and TABLE[1] == 1


def main():
    data = json.loads((HERE / "free_left_reachability.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    results = [{"artifact": c["artifact"], "width": c["width"], "free_origin_reachable": c["free_origin_reachable"],
                "verified_nodes_or_path_rows": control(c)} for c in data["controls"]]
    negatives = []

    def bad_case(name, bad, fn):
        reject(fn, bad)
        negatives.append(name)

    first = data["controls"][0]
    assert first["free_origin_reachable"] is False
    bad = copy.deepcopy(first)
    bad["graph"].pop()
    bad_case("complete free-origin ancestor node omitted", bad, control)
    bad = copy.deepcopy(first)
    index = next(i for i, (row, choices) in enumerate(bad["graph"]) if choices)
    bad["graph"][index][1].pop()
    bad_case("one exhaustive finite predecessor omitted", bad, control)
    bad = copy.deepcopy(first)
    bad["graph"][index][1][0][1] ^= 1
    bad_case("physical predecessor center choice altered", bad, control)
    bad = copy.deepcopy(first)
    bad["free_origin_reachable"] = True
    bad_case("origin-unreachable counterword promoted to free-origin reachable", bad, control)
    positive = next(c for c in data["controls"] if c["free_origin_reachable"])
    bad = copy.deepcopy(positive)
    bad["left_rows_hex"][1] = "0x0"
    bad_case("positive free-origin physical path corrupted", bad, control)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("two origin exclusions promoted to all-onset progress", bad, scope)
    bad = copy.deepcopy(data)
    bad["free_histories_are_actual_singleton_histories"] = True
    bad_case("free histories relabelled actual singleton H", bad, scope)
    bad = copy.deepcopy(first)
    bad["width"] += 1
    bad_case("absolute origin width altered", bad, control)
    sources = (Path(__file__), HERE / "verify_coverage.py", HERE / "verify_left_rank.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "exact_finite_predecessor_DAGs_proved": True, "controls": results,
               "current_signed_counterwords_free_origin_reachable": False,
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"free_left_reachability.json": hashlib.sha256((HERE / "free_left_reachability.json").read_bytes()).hexdigest()}}
    (HERE / "free_left_reachability_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "controls", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
