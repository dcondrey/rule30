"""Verify the opposite-phase two-update common-image block certificate."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from collections import deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
PREFIX = ("0", (203, 205))
LOOPS = {
    "U": ("0110110", (205, 70, 161, 80, 160, 210, 203, 205)),
    "V": ("1110110011", (205, 100, 26, 5, 10, 45, 188, 92, 164, 218, 205)),
}
PAST_BLOCKS = {
    (0, 1): ("1", {"U": "0100011", "V": "0010100001"}),
    (0, 2): ("1", {"U": "1000001", "V": "1010111101"}),
    (1, 1): ("0", {"U": "0010100", "V": "0100011010"}),
    (1, 2): ("1", {"U": "1010111", "V": "1000001011"}),
}


def local(left: int, center: int, right: int) -> int:
    return (30 >> (4 * left + 2 * center + right)) & 1


def bit(state: int, track: int, depth: int, offset: int) -> int:
    return (state >> (4 * track + 2 * (depth - 1) + offset)) & 1


def inverse_stack(state: int, output: int) -> int:
    result = 0
    previous = output
    for depth in range(2):
        a = (state >> (2 * depth)) & 1
        b = (state >> (2 * depth + 1)) & 1
        result |= (previous ^ (a | b)) << (2 * depth)
        result |= a << (2 * depth + 1)
        previous = a
    return result


def gate_matches(left_state: int, right_state: int, output: int) -> bool:
    for track in range(2):
        for depth in (1, 2):
            left = bit(left_state, track, depth, 0)
            center = bit(right_state, track, depth, 0)
            right = bit(right_state, track, depth, 1)
            target = output if depth == 1 else bit(right_state, track, 1, 0)
            if bit(left_state, track, depth, 1) != center:
                return False
            if local(left, center, right) != target:
                return False
    return True


def graph_control() -> dict:
    graph: list[list[tuple[int, int]]] = [[] for _ in range(256)]
    reverse: list[list[int]] = [[] for _ in range(256)]
    checks = 0
    for right in range(256):
        for output in (0, 1):
            left = inverse_stack(right & 15, output)
            left |= inverse_stack(right >> 4, output) << 4
            assert gate_matches(left, right, output)
            checks += 4
            graph[left].append((right, output))
            reverse[right].append(left)
    boundary = {
        state for state in range(256)
        if all(
            bit(state, track, depth, 0) == (track ^ (depth & 1))
            for track in (0, 1) for depth in (1, 2)
        )
    }
    assert PREFIX[1][0] in boundary
    reachable = set(boundary)
    queue = deque(boundary)
    while queue:
        left = queue.popleft()
        for right, _ in graph[left]:
            if right not in reachable:
                reachable.add(right)
                queue.append(right)

    visited: set[int] = set()
    order: list[int] = []

    def forward(vertex: int) -> None:
        visited.add(vertex)
        for neighbor, _ in graph[vertex]:
            if neighbor not in visited:
                forward(neighbor)
        order.append(vertex)

    for vertex in reachable:
        if vertex not in visited:
            forward(vertex)
    visited.clear()
    components: list[set[int]] = []
    for vertex in reversed(order):
        if vertex in visited:
            continue
        component = {vertex}
        visited.add(vertex)
        queue = deque([vertex])
        while queue:
            current = queue.popleft()
            for neighbor in reverse[current]:
                if neighbor in reachable and neighbor not in visited:
                    visited.add(neighbor)
                    component.add(neighbor)
                    queue.append(neighbor)
        components.append(component)
    cyclic = [
        component for component in components
        if len(component) > 1
        or any(right == left for left in component for right, _ in graph[left])
    ]
    assert len(boundary) == 16 and len(reachable) == 160
    assert len(cyclic) == 1 and len(cyclic[0]) == 50
    internal_edges = sum(
        right in cyclic[0] for left in cyclic[0] for right, _ in graph[left]
    )
    assert internal_edges == 88
    return {
        "states": 256,
        "boundary_states": len(boundary),
        "reachable_states": len(reachable),
        "cyclic_component_sizes": [len(component) for component in cyclic],
        "cyclic_internal_edges": internal_edges,
        "numbered_rule_gate_comparisons": checks,
    }


def controls() -> dict:
    gate_checks = 0
    reflected_path_rejections = 0
    for name, (output, path) in [("prefix", PREFIX), *LOOPS.items()]:
        assert len(path) == len(output) + 1
        if name != "prefix":
            assert path[0] == path[-1] == PREFIX[1][-1]
        for label, left, right in zip(output, path, path[1:]):
            assert gate_matches(left, right, int(label))
            gate_checks += 4
        for track in (0, 1):
            for depth in (1, 2):
                emitted = "".join(str(bit(state, track, depth, 0)) for state in path[1:])
                prefix, blocks = PAST_BLOCKS[track, depth]
                assert emitted == (prefix if name == "prefix" else blocks[name])
        if name != "prefix":
            reverse_path = tuple(reversed(path))
            rejected = any(
                not gate_matches(left, right, int(label))
                for label, left, right in zip(output[::-1], reverse_path, reverse_path[1:])
            )
            assert rejected
            reflected_path_rejections += 1

    comparisons = 0
    wrong_wall_rejections = 0
    reversed_orientation_rejections = 0
    for choices in itertools.product(LOOPS, repeat=4):
        guarded_choices = (*choices, "U")
        output = "0" + "".join(LOOPS[name][0] for name in guarded_choices)
        retained_length = 1 + sum(len(LOOPS[name][0]) for name in choices)
        for track in (0, 1):
            layers = {0: output}
            for depth in (1, 2):
                prefix, blocks = PAST_BLOCKS[track, depth]
                layers[depth] = prefix + "".join(blocks[name] for name in guarded_choices)
            for depth in (1, 2):
                wall = track ^ (depth & 1)
                row = [wall, *map(int, layers[depth])]
                target = list(map(int, layers[depth - 1][:retained_length]))
                actual = [local(row[j - 1], row[j], row[j + 1]) for j in range(1, retained_length + 1)]
                assert actual == target
                comparisons += retained_length
                assert local(1 - wall, row[1], row[2]) != target[0]
                wrong_wall_rejections += 1
                reflected = [local(row[j + 1], row[j], row[j - 1]) for j in range(1, retained_length + 1)]
                reversed_orientation_rejections += reflected != target
    assert comparisons == 2240
    assert wrong_wall_rejections == 64
    assert reversed_orientation_rejections == 63

    for left, right in itertools.product(LOOPS, repeat=2):
        assert "010" not in LOOPS[left][0] + LOOPS[right][0]
    assert all("010" not in "0" + loop[0] for loop in LOOPS.values())
    assert all("010" in PAST_BLOCKS[track, 1][1][name] for track in (0, 1) for name in LOOPS)
    assert LOOPS["U"][0][0] != LOOPS["V"][0][0]
    assert max(len(loop[0]) for loop in LOOPS.values()) == 10
    for output, _ in LOOPS.values():
        second_right_bit = int(output[0])
        assert {local(phase, 0, second_right_bit) for phase in (0, 1)} == {0, 1}
    return {
        "graph": graph_control(),
        "certificate_gate_comparisons": gate_checks,
        "four_block_concatenations": 16,
        "independent_forward_comparisons": comparisons,
        "wrong_wall_rejections": wrong_wall_rejections,
        "reflected_orientation_rejections": reversed_orientation_rejections,
        "reflected_loop_path_rejections": reflected_path_rejections,
        "reset_free_output_seams": 4,
        "reset_bearing_immediate_predecessor_blocks": 4,
        "prefix_code_first_bits": [LOOPS[name][0][0] for name in LOOPS],
        "prefix_count_bound": "at least 2^m distinct length-(10m+1) current prefixes, for every m>=1",
        "two_atom_completion_control": "X1 is initially 0 and becomes fair after one update; the law is not invariant",
        "loops": {name: {"output": output, "path": list(path)} for name, (output, path) in LOOPS.items()},
        "past_blocks": {
            f"track_{track}_time_minus_{depth}": {"prefix": prefix, "blocks": blocks}
            for (track, depth), (prefix, blocks) in PAST_BLOCKS.items()
        },
    }


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    report = HERE / "PAIR-AMBIGUITY-CONTROL.md"
    if args.report_sha:
        assert sha256(report) == args.report_sha, "Source differs from approved hash"
    if args.write_receipt and not args.report_sha:
        parser.error("--write-receipt requires --report-sha")
    result = {
        "status": "PASS",
        "controls": controls(),
        "sha256": {report.name: sha256(report), Path(__file__).name: sha256(Path(__file__))},
        "evidence_scope": (
            "Written all-spatial-length construction with two prescribed opposite alternating past updates "
            "and a full future periodic-center completion; no finite singleton ancestry, all-depth prehistory, "
            "temporal return, or invariant-law counterexample."
        ),
    }
    if args.write_receipt:
        destination = HERE / "phase_history_verification.json"
        destination.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        print(json.dumps({"status": "PASS", "receipt": str(destination), "controls": result["controls"]}))
    else:
        print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
