from __future__ import annotations

import hashlib
import json
from pathlib import Path

from left_guard import signature
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def left_step(row, c):
    return (row >> 1) ^ (row | (row << 1)) ^ (c * (1 - (row & 1)))


def predecessors(row):
    assert row > 0
    h = row.bit_length()
    results = []
    for c in (0, 1):
        for near in (0, 1):
            bits = [c, near]
            for j in range(1, h + 2):
                bits.append((row >> (j - 1) & 1) ^ (bits[j] | bits[j - 1]))
            candidate = sum(bits[j] << (j - 1) for j in range(1, h))
            if any(bits[h:]) or candidate.bit_length() != h - 1:
                continue
            assert left_step(candidate, c) == row
            results.append((candidate, c))
    return results


def search(target):
    reachable, graph, parent = {0: True}, {}, {}

    def visit(row):
        if row in reachable:
            return reachable[row]
        graph[row] = predecessors(row)
        for prev, c in graph[row]:
            if visit(prev):
                reachable[row] = True
                parent[row] = prev, c
                return True
        reachable[row] = False
        return False

    answer = visit(target)
    data = {"target_hex": hex(target), "width": target.bit_length(), "free_origin_reachable": answer,
            "graph": [[hex(row), [[hex(prev), c] for prev, c in graph[row]]] for row in sorted(graph)],
            "search_complete_for_unreachability": not answer}
    if answer:
        rows, centers, row = [target], [], target
        while row:
            row, c = parent[row]
            rows.append(row)
            centers.append(c)
        data.update(center_history=list(reversed(centers)), left_rows_hex=[hex(x) for x in reversed(rows)])
    return data


def main():
    controls = []
    for name in ("signed_second_image.json", "potential_face_candidate_4.json"):
        record = json.loads((HERE / name).read_text())
        word = record["counterexample"]["word"]
        result = search(signature(tuple(reversed(word))))
        result.update(artifact=name, dual=word)
        controls.append(result)
        print(json.dumps({"artifact": name, "width": result["width"], "free_origin_reachable": result["free_origin_reachable"],
                          "ancestor_nodes": len(result["graph"])}), flush=True)
    for core in ((1,), (2,), (1, 2, 0, 0), (2, 0, 0, 0)):
        result = search(signature(core))
        result.update(artifact="small_control", core=list(core))
        controls.append(result)
    sources = (Path(__file__), HERE / "left_guard.py", HERE / "PREREGISTRATION.md")
    data = {"controls": controls, "width_predecessor_descent_proved": True,
            "free_histories_are_actual_singleton_histories": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    save(HERE / "free_left_reachability.json", data)


if __name__ == "__main__":
    main()
