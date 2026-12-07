"""Ranks of periodic quiet histories and exact finite-return exclusions."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

from supports import nonnegative
from survivors import CAP_PATH, DFA, StateBudget, cap_language
from verify import numbered_rows


HERE = Path(__file__).resolve().parent
RELAY_COLUMNS = (6, 11, 10, 12, 8, 8, 12)
HistoryState = tuple[int, int, tuple[int, ...]]


def repeat_column(column: int, periods: int) -> int:
    if type(column) is not int or not 0 <= column < 16:
        raise ValueError("column must be a four-bit word")
    if type(periods) is not int or periods < 1:
        raise ValueError("periods must be a positive integer")
    return column * sum(1 << (4 * j) for j in range(periods))


def rotate(column: int, length: int) -> int:
    return (column >> 1) | ((column & 1) << (length - 1))


def predecessor(left: int, center: int, length: int) -> tuple[int, int]:
    return rotate(left, length) ^ (left | center), left


def viable(left: int, center: int, length: int) -> bool:
    return (left ^ rotate(center, length)) & center == center


def right_columns(left: int, center: int, length: int):
    if not viable(left, center, length):
        return
    fixed = (left ^ rotate(center, length)) & ~center & ((1 << length) - 1)
    subset = center
    while True:
        yield fixed | subset
        if subset == 0:
            break
        subset = (subset - 1) & center


def numbered_right_columns(left: int, center: int, length: int):
    forced = 0
    free = []
    for phase in range(length):
        desired = (center >> ((phase + 1) % length)) & 1
        gate = 4 * ((left >> phase) & 1) + 2 * ((center >> phase) & 1)
        choices = [right for right in (0, 1) if (30 >> (gate + right)) & 1 == desired]
        if not choices:
            return
        if len(choices) == 2:
            free.append(phase)
        elif choices[0]:
            forced |= 1 << phase
    for encoded in range(1 << len(free)):
        yield forced | sum(((encoded >> j) & 1) << phase for j, phase in enumerate(free))


def numbered_viable(left: int, center: int, length: int) -> bool:
    for phase in range(length):
        gate = 4 * ((left >> phase) & 1) + 2 * ((center >> phase) & 1)
        desired = (center >> ((phase + 1) % length)) & 1
        if all((30 >> (gate + right)) & 1 != desired for right in (0, 1)):
            return False
    return True


@dataclass(frozen=True)
class HistoryGraph:
    periods: int
    states: tuple[HistoryState, ...]
    edges: tuple[tuple[int, ...], ...]
    ranks: tuple[int, ...]
    capture_exits: int


def finite_ranks(edges: tuple[tuple[int, ...], ...]) -> tuple[int, ...]:
    predecessors = [[] for _ in edges]
    degree = [len(row) for row in edges]
    for source, row in enumerate(edges):
        for target in row:
            predecessors[target].append(source)
    pending = deque(i for i, value in enumerate(degree) if value == 0)
    ranks = [0] * len(edges)
    max_child = [0] * len(edges)
    for state in pending:
        ranks[state] = 1
    while pending:
        target = pending.popleft()
        for source in predecessors[target]:
            degree[source] -= 1
            max_child[source] = max(max_child[source], ranks[target])
            if degree[source] == 0:
                ranks[source] = max_child[source] + 1
                pending.append(source)
    return tuple(ranks)


def build_history(periods: int, state_limit: int = 20000) -> HistoryGraph:
    if type(periods) is not int or not 1 <= periods <= 4:
        raise ValueError("verified history period must be an integer from one through four")
    nonnegative(state_limit, "state_limit")
    if state_limit < 1:
        raise ValueError("state_limit must be positive")
    length = 4 * periods
    capture = cap_language(finite_zero_suffix=False)
    caps = (capture.transitions[capture.start][0],) * periods
    start = repeat_column(12, periods), repeat_column(6, periods), caps
    states = [start]
    index = {start: 0}
    edges = []
    capture_exits = 0
    for left, center, caps in states:
        outgoing = []
        for right in right_columns(left, center, length):
            if not viable(center, right, length):
                continue
            after = tuple(capture.transitions[state][(right >> (4 * phase)) & 1]
                          for phase, state in enumerate(caps))
            if any(state in capture.accepting for state in after):
                capture_exits += 1
                continue
            successor = center, right, after
            if successor not in index:
                if len(states) == state_limit:
                    raise StateBudget(f"period-{periods} history exceeded {state_limit} states")
                index[successor] = len(states)
                states.append(successor)
            outgoing.append(index[successor])
        edges.append(tuple(outgoing))
    encoded_edges = tuple(edges)
    return HistoryGraph(periods, tuple(states), encoded_edges, finite_ranks(encoded_edges), capture_exits)


def relay_cycle(periods: int, capture: DFA) -> tuple[HistoryState, ...]:
    left = repeat_column(12, periods)
    caps = (capture.start,) * periods
    result = []
    for column in RELAY_COLUMNS:
        center = repeat_column(column, periods)
        caps = tuple(capture.transitions[state][column & 1] for state in caps)
        result.append((left, center, caps))
        left = center
    return tuple(result)


def verify_history(graph: HistoryGraph) -> dict:
    periods, length = graph.periods, 4 * graph.periods
    assert type(periods) is int and 1 <= periods <= 4
    capture = cap_language(finite_zero_suffix=False)
    index = {state: i for i, state in enumerate(graph.states)}
    assert len(index) == len(graph.states) == len(graph.edges) == len(graph.ranks)
    cycle = relay_cycle(periods, capture)
    assert graph.states[0] == cycle[0]
    live = {index[state] for state in cycle}
    assert {i for i, rank in enumerate(graph.ranks) if rank == 0} == live
    capture_exits = 0
    checked = 0
    for i, (left, center, caps) in enumerate(graph.states):
        assert numbered_viable(left, center, length)
        expected = []
        for right in numbered_right_columns(left, center, length):
            checked += 1
            if not numbered_viable(center, right, length):
                continue
            after = tuple(capture.transitions[state][(right >> (4 * phase)) & 1]
                          for phase, state in enumerate(caps))
            if any(state in capture.accepting for state in after):
                capture_exits += 1
                continue
            expected.append(index[center, right, after])
        assert sorted(expected) == sorted(graph.edges[i]) and len(set(graph.edges[i])) == len(graph.edges[i])
        if i in live:
            position = cycle.index(graph.states[i])
            assert [target for target in graph.edges[i] if target in live] == [index[cycle[(position + 1) % 7]]]
        else:
            assert type(graph.ranks[i]) is int and graph.ranks[i] > 0
            assert all(0 < graph.ranks[target] < graph.ranks[i] for target in graph.edges[i])
    reachable = {0}
    pending = [0]
    for state in pending:
        for target in graph.edges[state]:
            if target not in reachable:
                reachable.add(target)
                pending.append(target)
    assert reachable == set(range(len(graph.states)))
    assert capture_exits == graph.capture_exits
    height = max(graph.ranks)
    return {"period_blocks": periods, "states": len(graph.states),
            "edges": sum(map(len, graph.edges)), "numbered_candidate_columns": checked,
            "capture_exits": capture_exits, "relay_cycle_states": len(live),
            "maximum_spatial_history_rank": height,
            "excluded_normalized_return_window": height + 7}


def verify_finite_strip(seed: int, graph: HistoryGraph, width: int) -> dict:
    nonnegative(seed, "seed")
    nonnegative(width, "width")
    periods, length = graph.periods, 4 * graph.periods
    rows = list(numbered_rows(seed, length, (0, 0, 1, 1)))
    packed = [sum(bit << i for i, bit in enumerate(row)) for row in rows]
    capture = cap_language()
    assert seed & 3 == 2
    assert all(not packed[4 * phase] & 1 and not capture.accepts(tuple(
        (packed[4 * phase] >> j) & 1 for j in range(packed[4 * phase].bit_length())))
        for phase in range(periods + 1))
    mask = (1 << width) - 1
    assert packed[0] & mask == packed[-1] & mask
    raw_capture = cap_language(finite_zero_suffix=False)
    caps = (raw_capture.start,) * periods
    left = repeat_column(12, periods)
    index = {state: i for i, state in enumerate(graph.states)}
    path = []
    for position in range(1, width + 1):
        center = sum(((packed[time] >> (position - 1)) & 1) << time for time in range(length))
        caps = tuple(raw_capture.transitions[state][(center >> (4 * phase)) & 1]
                     for phase, state in enumerate(caps))
        state = index[left, center, caps]
        if path:
            assert state in graph.edges[path[-1]]
        path.append(state)
        left = center
    return {"seed": seed, "period_blocks": periods, "repeated_prefix_bits": width,
            "history_path": path}


def main() -> None:
    receipts = []
    fixtures = []
    for periods in range(1, 5):
        graph = build_history(periods)
        checked = verify_history(graph)
        data = {"period_blocks": periods, "states": graph.states, "edges": graph.edges,
                "ranks": graph.ranks, "capture_exits": graph.capture_exits}
        artifact = json.dumps(data, separators=(",", ":")) + "\n"
        name = f"history-rank-p{periods:02d}.json"
        (HERE / name).write_text(artifact)
        receipts.append({**checked, "certificate": name,
                         "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest()})
        seed = sum(2 << (7 * j) for j in range(3)) | (14 << 21)
        fixtures.append(verify_finite_strip(seed, graph, 14 if periods <= 2 else 7))
        if periods == 2:
            nonrelay = verify_finite_strip(17087050, graph, 6)
            nonrelay["spatial_ranks"] = [graph.ranks[state] for state in nonrelay["history_path"]]
            assert nonrelay["spatial_ranks"] == [0, 0, 19, 18, 14, 5]
            fixtures.append(nonrelay)
        print(json.dumps(checked), flush=True)
    report = {"status": "passed", "scope": "Unique globally periodic quiet half-line for every fixed period, with exact spatial history ranks for periods one through four and finite uncaptured return exclusions; no global time rank or total capture theorem.",
              "periods": receipts, "finite_strip_fixtures": fixtures,
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "history_rank.py", "survivors.py", "supports.py", "defect_rank.py", "verify.py", "test_history_rank.py")},
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "history-rank-verification.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
