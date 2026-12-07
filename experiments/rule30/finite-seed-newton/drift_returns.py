"""Spatial induction for quiet returns with signed relay drift."""

from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass
from functools import cache
import hashlib
import json
from pathlib import Path

from defect_rank import assemble, normalize
from supports import nonnegative
from survivors import StateBudget
from verify import numbered_rows
from zero_suffix import DRIVE


HERE = Path(__file__).resolve().parent
CASES = ((1, -1), (1, 0), (1, 1), (1, 2), (2, -1), (2, 0), (2, 1))


def dimensions(periods: int, relay_change: int) -> tuple[int, int, int]:
    if type(periods) is not int or periods < 1:
        raise ValueError("periods must be a positive integer")
    if type(relay_change) is not int:
        raise ValueError("relay change must be an integer")
    time, displacement = 4 * periods, 7 * relay_change
    if time == displacement:
        raise ValueError("characteristic drift has no unique spatial predecessor")
    return time, displacement, time + max(time, abs(displacement))


@cache
def bulk_gate(source: int, time: int) -> int:
    for _ in range(time):
        source = (source << 1) ^ (source | (source >> 1))
    return (source >> time) & 1


@cache
def numbered_bulk_gate(source: int, time: int) -> int:
    row = tuple((source >> position) & 1 for position in range(2 * time + 1))
    for _ in range(time):
        row = tuple((30 >> (4 * row[position] + 2 * row[position + 1]
                            + row[position + 2])) & 1
                    for position in range(len(row) - 2))
    return row[0]


def spatial_predecessor(state: int, periods: int, relay_change: int,
                        *, independent: bool = False) -> int:
    time, displacement, width = dimensions(periods, relay_change)
    nonnegative(state, "state")
    if state.bit_length() > width:
        raise ValueError("state does not fit the spatial window")
    gate = numbered_bulk_gate if independent else bulk_gate
    mask = (1 << (2 * time + 1)) - 1
    if displacement > time:
        before = gate((state >> (displacement - time - 1)) & mask, time)
    else:
        before = ((state >> (time - displacement - 1)) & 1) ^ gate((state << 1) & mask, time)
    return ((state << 1) & ((1 << width) - 1)) | before


def relay_windows(width: int) -> dict[int, int]:
    return {sum(int((phase + position) % 7 == 2) << position
                for position in range(width)): phase for phase in range(7)}


@dataclass(frozen=True)
class DriftGraph:
    periods: int
    relay_change: int
    depths: tuple[tuple[int, int, int], ...]


def build_drift(periods: int, relay_change: int, state_limit: int = 1 << 18) -> DriftGraph:
    _, _, width = dimensions(periods, relay_change)
    nonnegative(state_limit, "state_limit")
    if state_limit < 1 or width >= state_limit.bit_length():
        raise StateBudget(f"drift graph requires 2^{width} spatial windows")
    count = 1 << width
    children = [[] for _ in range(count)]
    for state in range(count):
        children[spatial_predecessor(state, periods, relay_change)].append(state)
    relay = relay_windows(width)
    found = {state: (0, phase) for state, phase in relay.items()}
    pending = deque(relay)
    while pending:
        state = pending.popleft()
        depth, phase = found[state]
        for child in children[state]:
            if child not in found:
                found[child] = depth + 1, phase
                pending.append(child)
    return DriftGraph(periods, relay_change,
                      tuple((state, depth, phase) for state, (depth, phase) in sorted(found.items())))


def verify_drift(graph: DriftGraph) -> dict:
    time, displacement, width = dimensions(graph.periods, graph.relay_change)
    relay = relay_windows(width)
    records = {state: (depth, phase) for state, depth, phase in graph.depths}
    assert len(records) == len(graph.depths)
    assert len(relay) == 7
    assert all(type(state) is int and 0 <= state < 1 << width
               and type(depth) is int and depth >= 0
               and type(phase) is int and 0 <= phase < 7
               for state, depth, phase in graph.depths)
    assert {state: phase for state, (depth, phase) in records.items() if depth == 0} == relay
    heights = [0] * 7
    for state in range(1 << width):
        parent = spatial_predecessor(state, graph.periods, graph.relay_change, independent=True)
        if state in relay:
            assert parent in relay
        elif state in records:
            depth, phase = records[state]
            assert parent in records
            before_depth, before_phase = records[parent]
            assert depth == before_depth + 1 and phase == before_phase
            heights[phase] = max(heights[phase], depth)
        else:
            assert parent not in records
    by_defect = [heights[(position - width) % 7] for position in range(1, 8)]
    bound = max(height + position - width + max(time - displacement, 0)
                for position, height in enumerate(by_defect, 1))
    return {"periods": graph.periods, "relay_change": graph.relay_change,
            "spatial_window": width, "all_spatial_windows": 1 << width,
            "relay_component_windows": len(records),
            "maximum_branch_depth": max(heights), "depth_by_first_defect": by_defect,
            "excluded_common_core_prefix_width": bound}


def verify_negative_step() -> dict:
    for core in range(16):
        final = list(numbered_rows(2 | (core << 7), 4, DRIVE))[-1]
        packed = sum(bit << position for position, bit in enumerate(final))
        assert packed & 3 == 2
        assert (packed & 127 == 2) == (core & 3 == 2)
    return {"complete_four_bit_core_cones": 16,
            "minus_one_drift_excluded_common_core_prefix_width": 2}


def verify_return(core: int, layers: int, graph: DriftGraph, bound: int) -> dict:
    seed = assemble(layers, core)
    assert seed & 3 == 2
    rows = list(numbered_rows(seed, 4 * graph.periods, DRIVE))
    packed = [sum(bit << position for position, bit in enumerate(row)) for row in rows[::4]]
    assert all(row & 1 == 0 for row in packed)
    initial_layers, initial_core = normalize(seed)
    final_layers, final_core = normalize(packed[-1])
    assert final_layers - initial_layers == graph.relay_change
    difference = initial_core ^ final_core
    assert difference & ((1 << bound) - 1)
    common = (difference & -difference).bit_length() - 1
    return {"initial_core": core, "initial_counter": layers,
            "periods": graph.periods, "relay_change": graph.relay_change,
            "common_core_prefix_width": common, "excluded_width": bound,
            "numbered_rule_cells": sum(map(len, rows))}


def main() -> None:
    graphs = tuple(build_drift(*case) for case in CASES)
    checked = [verify_drift(graph) for graph in graphs]
    by_case = {(graph.periods, graph.relay_change): graph for graph in graphs}
    witnesses = [verify_return(core, 3, by_case[case], bound)
                 for case, core, bound in (((1, -1), 0, 2), ((1, 0), 66, 5),
                                          ((1, 1), 562918, 13), ((1, 2), 2490342, 10),
                                          ((2, 1), 30602, 9))]
    assert all(witness["common_core_prefix_width"] == witness["excluded_width"] - 1
               for witness in witnesses)
    artifact = json.dumps({"graphs": [asdict(graph) for graph in graphs]}, separators=(",", ":")) + "\n"
    name = "drift-return-certificate.json"
    (HERE / name).write_text(artifact)
    report = {
        "status": "passed",
        "scope": "Spatial induction excludes noncharacteristic quiet relative returns at every period and signed relay drift, with sharper independently checked finite graphs. One-block bounds 2,5,13,10 and the two-block +1 bound 9 are sharp. No global debt or entry theorem is asserted.",
        "graphs": checked, "negative_step": verify_negative_step(), "sharp_witnesses": witnesses,
        "certificate": name, "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
        "sha256": {filename: hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
                   for filename in ("RESULTS.md", "drift_returns.py", "test_drift_returns.py",
                                    "defect_rank.py", "verify.py", "zero_suffix.py")},
    }
    (HERE / "drift-return-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "graphs": checked, "sharp_witnesses": witnesses}, indent=2))


if __name__ == "__main__":
    main()
