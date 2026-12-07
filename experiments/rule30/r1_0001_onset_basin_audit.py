#!/usr/bin/env python3
"""Exact small onset-prefix basins for the periodically driven 0001 half-line."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

DRIVE = (0, 0, 0, 1)
TARGET = {4, 12, 14}  # increasing-site strings 0010,0011,0111
TABLE = (0, 1, 1, 1, 1, 0, 0, 0)  # index 4*left+2*centre+right


def word(value: int, width: int) -> str:
    return "".join(str((value >> j) & 1) for j in range(width))


def step(row: int, boundary: int) -> int:
    return ((row << 1) | boundary) ^ (row | (row >> 1))


def cone(value: int, width: int, steps: int, phase: int = 0) -> tuple[int, tuple[int, ...]]:
    row = [(value >> j) & 1 for j in range(width + steps)]
    scalar_trace = []
    packed = value
    packed_trace = []
    for t in range(steps):
        boundary = DRIVE[(phase + t) % 4]
        scalar_trace.append(row[0])
        packed_trace.append(packed & 1)
        row = [TABLE[4 * (boundary if j == 0 else row[j - 1])
                     + 2 * row[j] + row[j + 1]]
               for j in range(len(row) - 1)]
        packed = step(packed, boundary)
    scalar = sum(bit << j for j, bit in enumerate(row))
    assert scalar == (packed & ((1 << width) - 1))
    assert scalar_trace == packed_trace
    return scalar, tuple(scalar_trace)


def basin(graph: dict[int, set[int]], target: set[int]) -> tuple[dict[int, int], list[int]]:
    rank = {w: 0 for w in graph if w & 15 in target}
    layers = [len(rank)]
    while True:
        new = {w for w in graph if w not in rank and graph[w] <= rank.keys()}
        if not new:
            break
        new_ranks = {w: 1 + max(rank[v] for v in graph[w]) for w in new}
        rank.update(new_ranks)
        layers.append(len(new))
    # Ranked nodes decrease rank until reaching the invariant target;
    # every unranked node has an unranked successor in this graph.
    assert all(graph[w] <= rank.keys() for w in rank)
    assert all(any(v not in rank for v in graph[w]) for w in graph if w not in rank)
    return rank, layers


def graph_audits() -> tuple[dict, int, int]:
    reports = {}
    block_checks = phase_checks = 0
    for width in (4, 8):
        graph = {}
        for prefix in range(1 << width):
            graph[prefix] = {cone(prefix | (tail << width), width, 4)[0]
                             for tail in range(16)}
            block_checks += 16
        rank, layers = basin(graph, TARGET)
        expanded_rank, expanded_layers = basin(graph, TARGET | {8})
        deterministic = {w: next(iter(outputs)) for w, outputs in graph.items()
                         if len(outputs) == 1}
        for start in deterministic:
            seen = set()
            current = start
            while current in deterministic:
                assert current not in seen, (width, "deterministic cycle", start)
                seen.add(current)
                current = deterministic[current]
        phases = {}
        for phase in range(4):
            delta = (-phase) % 4
            admitted = {}
            for prefix in graph:
                outputs = {cone(prefix | (tail << width), width, delta, phase)[0]
                           for tail in range(1 << delta)}
                phase_checks += 1 << delta
                if outputs <= rank.keys():
                    admitted[word(prefix, width)] = delta + 4 * max(rank[v] for v in outputs)
            phases[str(phase)] = {
                "drive_rotation": "".join(map(str, DRIVE[phase:] + DRIVE[:phase])),
                "admitted_count": len(admitted),
                "maximum_delay": max(admitted.values(), default=None),
                "entry_delay_by_prefix": admitted,
            }
        reports[str(width)] = {
            "rank_layers": layers, "certified_basin_count": len(rank),
            "unresolved_count": len(graph) - len(rank),
            "no_deterministic_successor_cycles": True,
            "expanded_K_plus_D_layers": expanded_layers,
            "expanded_K_plus_D_count": len(expanded_rank),
            "prefixes": {word(w, width): {
                "rank": rank.get(w),
                "successors": [word(v, width) for v in sorted(graph[w])],
            } for w in graph},
            "onset_phases": phases,
        }
    assert reports["4"]["rank_layers"] == [3, 4]
    assert reports["8"]["rank_layers"] == [48, 112, 19, 6, 1]
    assert reports["8"]["unresolved_count"] == 70
    assert reports["8"]["expanded_K_plus_D_layers"] == [64, 116, 22, 7, 1]
    assert [reports["8"]["onset_phases"][str(p)]["admitted_count"]
            for p in range(4)] == [186, 184, 169, 165]
    return reports, block_checks, phase_checks


def extra_controls() -> dict:
    for tail in range(16):
        result, trace = cone(8 | (tail << 4), 4, 4)
        a, b, c = (tail >> 0) & 1, (tail >> 1) & 1, (tail >> 2) & 1
        assert result == (12 if a and (b or c) else 8)
        assert trace == (0, 0, 0, 1)
    strings = ("0000100", "0001110", "0011001", "1110111")
    rows = [tuple(map(int, s)) for s in strings]
    for t in range(4):
        for x in range(7):
            a, b, c = rows[t][(x - 1) % 7], rows[t][x], rows[t][(x + 1) % 7]
            assert (a ^ (b | c)) == rows[(t + 1) % 4][x]
        assert rows[t][0] == rows[t][1] == DRIVE[t]
    truncations = []
    for m in range(1, 9):
        length = 4 * m + 4
        value = sum(rows[0][(x + 1) % 7] << x for x in range(length))
        scalar = {x + 1 for x in range(length) if (value >> x) & 1}
        for t in range(4 * m + 1):
            assert value == sum(1 << (x - 1) for x in scalar)
            assert tuple((value >> j) & 1 for j in range(4)) == tuple(
                rows[t % 4][(j + 1) % 7] for j in range(4))
            if t % 4 == 0:
                assert value & 15 == 8
            boundary = DRIVE[t % 4]
            scalar = {x for x in range(1, length + t + 2)
                      if TABLE[4 * (boundary if x == 1 else int(x - 1 in scalar))
                               + 2 * int(x in scalar) + int(x + 1 in scalar)]}
            value = step(value, boundary)
        truncations.append({"m": m, "support_bound": length,
                            "last_checked_K_avoidance_time": 4 * m})
    return {"D_transition_cones": 16, "archived_torus_local_updates": 28,
            "finite_truncation_controls": truncations,
            "no_infinite_K_avoidance_claim_for_finite_truncations": True}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("r1-0001-onset-basin-audit.json"))
    args = parser.parse_args()
    reports, blocks, phases = graph_audits()
    result = {"status": "PASS", "four_step_complete_cones": blocks,
              "phase_alignment_complete_cones": phases,
              "basins": reports, "extra_controls": extra_controls(),
              "scope": "Uniform sufficient onset-prefix certificates; no universal finite-row lock.",
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "block_cones": blocks,
                      "phase_cones": phases, "width_eight_K_basin": 186,
                      "width_eight_unresolved": 70}))


if __name__ == "__main__":
    main()
