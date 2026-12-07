"""Exact drive translation and a finite rank for quiet excursions."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path

from survivors import CAP_PATH, macro
from verify import numbered_block, numbered_rows


HERE = Path(__file__).resolve().parent
QUIET_HEADS = frozenset((2, 6, 10, 18, 26))
CLEAN_HEADS = frozenset((2, 10))
BAD_HEADS = QUIET_HEADS - CLEAN_HEADS


def bad_graph(width: int) -> dict[int, frozenset[int]]:
    if type(width) is not int or width < 5:
        raise ValueError("width must be an integer at least five")
    mask = (1 << width) - 1
    states = {row for row in range(1 << width) if row & 31 in BAD_HEADS}
    return {row: frozenset(macro(row | (exterior << width)) & mask
                           for exterior in range(16)) & states for row in states}


def ranks(graph: dict[int, frozenset[int]]) -> dict[int, int]:
    remaining = set(graph)
    result = {}
    rank = 0
    while remaining:
        sinks = {row for row in remaining if not graph[row] & remaining}
        if not sinks:
            raise ValueError("the graph has a directed cycle")
        rank += 1
        for row in sinks:
            result[row] = rank
        remaining -= sinks
    assert all(result[target] < result[row] for row, edges in graph.items() for target in edges)
    return result


def first_return(row: int) -> tuple[str, int, int]:
    if type(row) is not int or row < 0 or row & 31 not in CLEAN_HEADS:
        raise ValueError("row must be a finite seed with a clean five-cell head")
    for block in range(1, 8):
        row = macro(row)
        if row & 1:
            return "rise", block, row
        if row & 31 in CLEAN_HEADS:
            assert block <= 6
            return "clean_return", block, row
    raise AssertionError("bounded return theorem violated")


def check_translation() -> dict:
    for exterior in range(16):
        inner, _ = numbered_block(2, exterior, 2, (0, 0, 1, 1))
        outer, pattern = numbered_block(8, exterior, 4)
        middle, _ = numbered_block(4, exterior, 3)
        assert outer == 4 * inner and middle == 2 * inner
        assert pattern == (0, 0, 0)
    closure_cones = 0
    for prefix in (1, 2, 3):
        for exterior in range(16):
            successor, _ = numbered_block(prefix, exterior, 2, (0, 0, 1, 1))
            assert successor in (1, 2, 3)
            row = [((prefix | (exterior << 2)) >> i) & 1 for i in range(6)]
            trace = []
            for wall in (0, 0, 1, 1):
                trace.append(row[0])
                padded = [wall, *row]
                row = [(30 >> (4 * padded[i - 1] + 2 * padded[i] + padded[i + 1])) & 1
                       for i in range(1, len(row))]
            assert trace == [prefix & 1, 1, 1, 0]
            closure_cones += 1
    fixtures = []
    for initial, expected in ((2, None), (14, 1), (18, 2), (138, None)):
        inner, outer = initial, 4 * initial
        first_rise = None
        for block in range(9):
            assert outer == 4 * inner
            if inner & 1:
                assert outer & 15 in (4, 12, 14)
                first_rise = block
                break
            assert outer & 15 == 8
            inner, outer = macro(inner), macro(outer, (0, 0, 0, 1))
        assert first_rise == expected
        fixtures.append({"inner_seed": initial, "outer_seed": 4 * initial,
                         "first_rise_block_within_8": first_rise})
    return {"translation_cones": 16, "invariant_A_cones": closure_cones,
            "fixtures": fixtures}


def check_gate() -> int:
    for row in range(2, 32, 4):
        expected = ((row >> 2) & 1) & (((row >> 3) | (row >> 4)) & 1)
        assert (expected == 0) == (row in QUIET_HEADS)
        for exterior in range(16):
            successor, _ = numbered_block(row, exterior, 5, (0, 0, 1, 1))
            assert successor & 1 == expected
    cap = next(c for c in json.loads(CAP_PATH.read_text()) if c["name"] == "X")
    assert {row & 31 for row in cap["states"]} == CLEAN_HEADS
    return 128


def check_rank(graph: dict[int, frozenset[int]], rank: dict[int, int]) -> int:
    assert set(rank) == set(graph)
    mask = (1 << 13) - 1
    for row in graph:
        for exterior in range(16):
            numbered, _ = numbered_block(row, exterior, 13, (0, 0, 1, 1))
            assert numbered == macro(row | (exterior << 13)) & mask
            if numbered & 31 in BAD_HEADS:
                assert numbered in graph[row] and rank[numbered] < rank[row]
    assert max(rank.values()) == 5
    return len(graph) * 16


def check_return_fixtures() -> list[dict]:
    result = []
    for seed in (2, 10, 34, 138, 522, 2050):
        kind, block, row = first_return(seed)
        rows = list(numbered_rows(seed, 4 * block, (0, 0, 1, 1)))
        oracle = sum(bit << i for i, bit in enumerate(rows[-1]))
        assert oracle == row
        for earlier in range(1, block):
            encoded = sum(bit << i for i, bit in enumerate(rows[4 * earlier]))
            assert not encoded & 1 and encoded & 31 not in CLEAN_HEADS
        result.append({"seed": seed, "kind": kind, "block": block, "row": row})
    return result


def check_sharpness() -> dict:
    cap = next(c for c in json.loads(CAP_PATH.read_text()) if c["name"] == "X")
    cap_states = frozenset(cap["states"])
    for row in cap_states:
        for exterior in range(16):
            successor, pattern = numbered_block(row, exterior, 14, (0, 0, 1, 1))
            assert successor in cap_states and pattern == (0, 1)
    rows = list(numbered_rows(570, 24, (0, 0, 1, 1)))
    heads = [sum(bit << i for i, bit in enumerate(rows[time][:5])) for time in range(0, 25, 4)]
    assert heads == [26, 18, 6, 18, 6, 2, 10]
    final_prefix = sum(bit << i for i, bit in enumerate(rows[-1][:14]))
    assert final_prefix == 6666 and final_prefix in cap_states
    return {"seed": 570, "heads": heads, "first_clean_block": 5,
            "cap_block": 6, "cap_prefix": final_prefix, "cap_closure_cones": 240}


def main() -> None:
    cycles = []
    for width, cycle, exteriors in ((5, (6, 18), (4, 4)), (9, (390, 402), (1, 0))):
        graph = bad_graph(width)
        for i, row in enumerate(cycle):
            successor = cycle[(i + 1) % 2]
            assert successor in graph[row]
            assert numbered_block(row, exteriors[i], width, (0, 0, 1, 1))[0] == successor
        try:
            ranks(graph)
        except ValueError:
            pass
        else:
            raise AssertionError("cycle escaped the checker")
        cycles.append({"width": width, "cycle": cycle, "exteriors": exteriors})
    graph = bad_graph(13)
    rank = ranks(graph)
    certificate = {"drive": [0, 0, 1, 1], "width": 13, "bad_heads": sorted(BAD_HEADS),
                   "rank": {str(row): rank[row] for row in sorted(rank)}}
    artifact = json.dumps(certificate, indent=2) + "\n"
    (HERE / "quiet-return-ranks.json").write_text(artifact)
    report = {"status": "passed", "scope": "Full-tail drive translation and bounded clean-head returns; eventual cap capture remains unproved.",
              "translation": check_translation(), "gate_cones": check_gate(),
              "rank_cones": check_rank(graph, rank),
              "rank_distribution": dict(sorted(Counter(rank.values()).items())),
              "maximum_bad_run": max(rank.values()), "quiet_return_bound_blocks": 6,
              "return_or_rise_bound_blocks": 7, "return_decision_prefix_bits": 29,
              "coarse_graph_cycles": cycles, "return_fixtures": check_return_fixtures(),
              "sharp_bad_run_fixture": check_sharpness(),
              "rank_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "quiet_returns.py", "survivors.py", "verify.py", "test_quiet.py")},
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "quiet-return-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "rank_cones", "rank_distribution",
                                                  "quiet_return_bound_blocks", "return_or_rise_bound_blocks")}, indent=2))


if __name__ == "__main__":
    main()
