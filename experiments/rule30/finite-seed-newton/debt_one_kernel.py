"""Causal projections for X-free histories confined to debt zero or one."""

from __future__ import annotations

import json
from collections import deque
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory

from defect_rank import core_step, normalize
from relay_noncrossing import CERTIFICATE, compile_program, decode
from survivors import macro
from zero_change_kernel import cyclic_components
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent
INCOMPATIBLE_PREFIXES = (1559690, 7605506, 2380034, 6817026, 9031938,
                         4097282, 29946114, 7841026, 26374402, 12838146)


def band_graph() -> dict[int, tuple[int, ...]]:
    width = 14
    mask = (1 << width) - 1
    caps = cap_states()
    cores = [p for p in range(1 << width) if p & 127 != 2 and p not in caps]
    keys = {p | (debt << width) for p in cores for debt in (0, 1)
            if debt or p & 3 == 2}
    edges = {}
    for key in sorted(keys):
        debt, prefix = key >> width, key & mask
        successors = set()
        if prefix & 3 != 2:
            change, successor = core_step(prefix)
            assert debt == 1 and change == -1
            if successor & mask in keys:
                successors.add(successor & mask)
        elif macro(prefix) & 127 != 2:
            for tail in range(16):
                successor = (macro(prefix | (tail << width)) & mask) | (debt << width)
                if successor in keys:
                    successors.add(successor)
        elif debt == 0:
            for tail in range(1 << 11):
                change, successor = normalize(macro(prefix | (tail << width)))
                assert 1 <= change <= 2
                target = (successor & mask) | (1 << width)
                if change == 1 and target in keys:
                    successors.add(target)
        edges[key] = tuple(sorted(successors))
    return edges


def physical_lift(component: tuple[int, ...]) -> dict[int, tuple[int, ...]]:
    nodes = set()
    for key in component:
        debt, prefix = key >> 14, key & 16383
        if debt == 0:
            nodes.update(prefix | (tail << 14) for tail in range(128))
        else:
            assert debt == 1
            nodes.add(2 | (prefix << 7))
    mask = (1 << 21) - 1
    return {
        p: tuple(sorted({macro(p | (tail << 21)) & mask for tail in range(16)} & nodes))
        for p in sorted(nodes)
    }


def physical_refinement(component: tuple[int, ...]) -> dict[int, tuple[int, ...]]:
    nodes = {p | (tail << 21) for p in component for tail in range(16)}
    mask = (1 << 25) - 1
    return {
        p: tuple(sorted({macro(p | (tail << 25)) & mask for tail in range(16)} & nodes))
        for p in sorted(nodes)
    }


def restoration_cycle(edges: dict[int, tuple[int, ...]], component: tuple[int, ...]) -> list[dict]:
    members = set(component)
    restricted = {p: tuple(q for q in edges[p] if q in members) for p in component}
    first, second = next((p, q) for p, successors in restricted.items() for q in successors
                         if p & 127 != 2 and q & 127 == 2)
    parent = {second: None}
    pending = deque((second,))
    while first not in parent:
        p = pending.popleft()
        for q in restricted[p]:
            if q not in parent:
                parent[q] = p
                pending.append(q)
    path = [first]
    p = first
    while p != second:
        p = parent[p]
        path.append(p)
    cycle = [first, *reversed(path[1:])]
    fixtures = []
    mask = (1 << 25) - 1
    for i, p in enumerate(cycle):
        q = cycle[(i + 1) % len(cycle)]
        exterior = next(tail for tail in range(16) if macro(p | (tail << 25)) & mask == q)
        initial = p | (exterior << 25)
        successor = macro(initial)
        fixtures.append({"prefix": p, "tail": exterior, "next_prefix": q,
                         "seed": initial, "successor": successor,
                         "debt": normalize(initial)[0], "next_debt": normalize(successor)[0]})
    return fixtures


def two_block_graph(component: tuple[int, ...]) -> dict[int, tuple[int, ...]]:
    nodes = set(component)
    mask = (1 << 25) - 1
    edges = {}
    for source in component:
        targets = set()
        for exterior in range(256):
            middle = macro(source | (exterior << 25))
            if middle & mask in nodes:
                target = macro(middle) & mask
                if target in nodes:
                    targets.add(target)
        edges[source] = tuple(sorted(targets))
    return edges


def four_block_graph(odd_component: tuple[int, ...],
                     even_component: tuple[int, ...]) -> dict[int, tuple[int, ...]]:
    odd, even = set(odd_component), set(even_component)
    mask = (1 << 25) - 1
    edges = {}
    for source in even_component:
        targets = set()
        for low in range(256):
            prefix = source | (low << 25)
            middle = macro(prefix)
            if middle & mask not in odd:
                continue
            if macro(middle) & mask not in even:
                continue
            for high in range(256):
                row = macro(macro(prefix | (high << 33)))
                row = macro(row)
                if row & mask not in odd:
                    continue
                target = macro(row) & mask
                if target in even:
                    targets.add(target)
        edges[source] = tuple(sorted(targets))
    return edges


def noncrossing_cycle_offsets(fixtures: list[dict]) -> list[dict]:
    raw = decode(json.loads(CERTIFICATE.read_text()))
    members = {state[0] for state in struct.iter_unpack("<I", raw)}
    result = []
    for offset in range(4):
        missing = []
        for i, fixture in enumerate(fixtures):
            debt, core = normalize(fixture["seed"])
            level = offset + debt
            region = level + 1 if level <= 1 else 5 + level % 2
            state = (core & ((1 << 18) - 1)) | (region << 18)
            if state not in members:
                missing.append(i)
        result.append({"offset": offset, "missing_indices": missing})
    return result


def verify_shared_tail(checker: Path, fixtures: list[dict]) -> dict:
    assert tuple(row["prefix"] for row in fixtures[:10]) == INCOMPATIBLE_PREFIXES
    source = (HERE / "check_restoration_cycle.c").read_text()
    declared = re.search(r"prefixes\[\]\s*=\s*\{([^}]+)\}", source)
    assert declared is not None
    assert tuple(map(int, re.findall(r"\d+", declared[1]))) == INCOMPATIBLE_PREFIXES
    checked = json.loads(subprocess.run([str(checker)], check=True,
                                        capture_output=True, text=True).stdout)
    assert checked["status"] == "passed" and checked["counts"][-1] == 0
    assert checked["counts"][:7] == [1, 3, 20, 52, 832, 10240, 110848]
    assert checked["input_cone"] == 61 and checked["failed_transition"] == 9
    return checked


def main() -> None:
    base = band_graph()
    components = cyclic_components(base)
    assert len(base) == 20194
    assert sorted(map(len, components)) == [2, 2, 6, 7, 440]
    mixed = [c for c in components if any(key >> 14 == 1 for key in c)]
    assert len(mixed) == 1 and len(mixed[0]) == 440
    physical = physical_lift(mixed[0])
    assert len(physical) == 1583
    recurrent = cyclic_components(physical)
    assert len(recurrent) == 1 and len(recurrent[0]) == 209
    refined = physical_refinement(recurrent[0])
    refined_recurrent = cyclic_components(refined)
    assert len(refined_recurrent) == 1 and len(refined_recurrent[0]) == 549
    projection = {p & ((1 << 21) - 1) for p in refined_recurrent[0]}
    assert len(projection) == 133
    fixtures = restoration_cycle(refined, refined_recurrent[0])
    doubled = cyclic_components(two_block_graph(refined_recurrent[0]))
    assert len(doubled) == 1 and len(doubled[0]) == 422
    quadrupled = cyclic_components(four_block_graph(refined_recurrent[0], doubled[0]))
    assert len(quadrupled) == 1 and len(quadrupled[0]) == 265
    offsets = noncrossing_cycle_offsets(fixtures)
    assert all(not result["missing_indices"] for result in offsets)
    with TemporaryDirectory(prefix="rule30-restoration-cycle-") as directory:
        checker = Path(directory) / "checker"
        compile_program("check_restoration_cycle.c", checker)
        shared_tail = verify_shared_tail(checker, fixtures)
    report = {"base_vertices": len(base), "base_components": [list(c) for c in components],
              "physical_vertices": len(physical),
              "physical_components": [list(c) for c in recurrent],
              "physical_lift_width": 25,
              "physical_lift_components": [list(c) for c in refined_recurrent],
              "physical_lift_projection_count": len(projection),
              "mixed_cycle_25": fixtures, "shared_tail_check": shared_tail,
              "two_block_25_components": [list(c) for c in doubled],
              "four_block_25_components": [list(c) for c in quadrupled],
              "noncrossing_cycle_offsets": offsets,
              "scope": "finite causal projections; no band-termination theorem asserted"}
    (HERE / "debt-one-kernel-computation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"base_vertices": len(base), "base_cyclic_sizes": list(map(len, components)),
                      "mixed_debt_zero_prefixes": [p for p in mixed[0] if p < 16384],
                      "physical_vertices": len(physical),
                      "physical_cyclic_sizes": list(map(len, recurrent))}))
    for component in recurrent:
        if len(component) <= 16:
            print(json.dumps({"physical_component": list(component)}))


if __name__ == "__main__":
    main()
