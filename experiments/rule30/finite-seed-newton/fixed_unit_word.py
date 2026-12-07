"""Realize finite unit histories from an exactly checked infinite tail word."""

from __future__ import annotations

from collections import deque
from functools import cache
import json
from pathlib import Path

from additive_rank import edge_output
from defect_rank import core_step, normalize
from relay_debt import debt_orbit
from verify import numbered_block, numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def produce() -> dict:
    gates = [edge_output(p, 1) for p in range(512)]
    assert gates == [edge_output(p, 1, independent=True) for p in range(512)]
    edges = {p: [(p >> 1) | (b << 10) for b in (0, 1)
                 if (p & 1) == gates[(p | (b << 11)) >> 3]] for p in range(2048)}
    reverse = [[] for _ in range(2048)]
    for p, children in edges.items():
        for child in children:
            reverse[child].append(p)
    degrees = [len(edges[p]) for p in range(2048)]
    dead = set(p for p in edges if not edges[p])
    queue = deque(sorted(dead))
    while queue:
        q = queue.popleft()
        for p in reverse[q]:
            degrees[p] -= 1
            if not degrees[p]:
                dead.add(p)
                queue.append(p)
    alive = set(edges) - dead
    for start in sorted(alive):
        if start & 3 != 2 or start & 127 == 2:
            continue
        if numbered_block(start & 127, start >> 7, 7, DRIVE)[0] != 2:
            continue
        stack = [(start, [start], [start >> i & 1 for i in range(11)])]
        found = None
        while stack:
            node, path, bits = stack.pop()
            if len(path) == 4:
                if sum(b << i for i, b in enumerate(bits[:14])) not in cap_states():
                    found = (node, path, bits)
                    break
                continue
            for q in reversed(edges[node]):
                if q in alive:
                    stack.append((q, path + [q], bits + [q >> 10]))
        if found is None:
            continue
        node, path, bits = found
        seen = {}
        while node not in seen:
            seen[node] = len(path) - 1
            q = next(q for q in edges[node] if q in alive)
            path.append(q)
            bits.append(q >> 10)
            node = q
        begin = seen[node]
        period = len(path) - 1 - begin
        candidate = {"prefix": bits[:begin], "period": bits[begin:begin + period],
                     "graph_path": path, "vertices": 2048, "live_vertices": len(alive)}
        if word(candidate, 14) & 16383 in cap_states():
            continue
        return candidate
    wall_roots = [p for p in edges if p & 3 == 2 and p & 127 != 2
                  and numbered_block(p & 127, p >> 7, 7, DRIVE)[0] == 2]
    return {"fixed_unit_word": None, "vertices": 2048, "live_vertices": len(alive),
            "live_words": sorted(alive), "wall_roots": wall_roots,
            "live_wall_roots": sorted(set(wall_roots) & alive)}


def bit(certificate: dict, i: int) -> int:
    prefix, period = certificate["prefix"], certificate["period"]
    return prefix[i] if i < len(prefix) else period[(i - len(prefix)) % len(period)]


def word(certificate: dict, cells: int) -> int:
    return sum(bit(certificate, i) << i for i in range(cells))


def verify(certificate: dict) -> dict:
    prefix, period = certificate["prefix"], certificate["period"]
    assert period and all(b in (0, 1) for b in prefix + period)
    n = len(prefix) + len(period) + 11
    for i in range(n):
        row = [bit(certificate, j) for j in range(i + 3, i + 12)]
        for _ in range(4):
            row = [(30 >> (4 * row[j - 1] + 2 * row[j] + row[j + 1])) & 1
                   for j in range(1, len(row) - 1)]
        assert row == [bit(certificate, i)]
    length = n + 7
    initial = word(certificate, length + 4)
    output, _ = numbered_block(initial & ((1 << length) - 1), initial >> length, length, DRIVE)
    expected = 2 | (word(certificate, length - 7) << 7)
    assert output == expected
    head = word(certificate, 18)
    assert head & 3 == 2 and head & 127 != 2 and head & 16383 not in cap_states()
    cases = []
    for units in (1, 2, 4, 8):
        cells = 11 * units + 18
        seed = word(certificate, cells)
        orbit = debt_orbit(seed, units)
        assert [d for d, _ in orbit] == list(range(units + 1))
        assert all(core & ((1 << 18) - 1) == head for _, core in orbit)
        numbered = []
        for time, row in enumerate(numbered_rows(seed, 4 * units, DRIVE)):
            if time % 4 == 0:
                numbered.append(normalize(sum(b << j for j, b in enumerate(row))))
        assert numbered == list(orbit)
        cases.append({"units": units, "initial_cells": cells, "seed": seed,
                      "initial_width": seed.bit_length(), "final_width": orbit[-1][1].bit_length()})
    return {"substance": "certified finite computation", "word": certificate,
            "head18": head, "checked_identity_output_cells": length, "finite_family_samples": cases}


def verify_exclusion(certificate: dict) -> dict:
    gates = []
    for p in range(512):
        row = [(p >> i) & 1 for i in range(9)]
        for _ in range(4):
            row = [(30 >> (4 * row[i - 1] + 2 * row[i] + row[i + 1])) & 1
                   for i in range(1, len(row) - 1)]
        gates.append(row[0])
    edges = {p: [(p >> 1) | (b << 10) for b in (0, 1)
                 if (p & 1) == gates[(p | (b << 11)) >> 3]] for p in range(2048)}
    remaining = set(edges)
    height = {}
    while True:
        removed = [p for p in sorted(remaining) if all(q in height for q in edges[p])]
        if not removed:
            break
        for p in removed:
            height[p] = max((height[q] + 1 for q in edges[p]), default=0)
        remaining.difference_update(removed)
    assert sorted(remaining) == certificate["live_words"]
    roots = [p for p in range(2048) if p & 3 == 2 and p & 127 != 2
             and numbered_block(p & 127, p >> 7, 7, DRIVE)[0] == 2]
    assert roots == certificate["wall_roots"]
    assert all(p in height for p in roots)

    @cache
    def least_tail(node, length):
        if not length:
            return 0
        return min((q >> 10) | (least_tail(q, length - 1) << 1)
                   for q in edges[node] if height[q] >= length - 1)

    maximum = -1
    witness = None
    selectors = 0
    for p in range(2, 1 << 18, 4):
        if p & 127 == 2 or core_step(p)[0] != 1:
            continue
        selectors += 1
        r = next((i for i in range(7) if ((p >> i) & 1) != gates[(p >> (i + 3)) & 511]), 7)
        source = p
        if r == 7:
            node = p >> 7
            assert node in height
            r += height[node]
            source |= least_tail(node, height[node]) << 18
        if r > maximum or (r == maximum and source < witness):
            maximum, witness = r, source
    change, child = core_step(witness)
    assert change == 1
    assert (witness ^ child) & ((1 << maximum) - 1) == 0
    assert (witness ^ child) >> maximum & 1
    orbit = debt_orbit(witness, 100)
    stop = next((k for k, (d, core) in enumerate(orbit)
                 if d < 0 or core & 16383 in cap_states()), None)
    horizon = 100 if stop is None else stop
    observed = orbit[:horizon + 1]
    numbered = []
    for time, row in enumerate(numbered_rows(witness, 4 * horizon, DRIVE)):
        if time % 4 == 0:
            numbered.append(normalize(sum(b << j for j, b in enumerate(row))))
    if observed[-1][0] < 0:
        assert numbered[:-1] == list(observed[:-1])
    else:
        assert numbered == list(observed)
    return {"substance": "certified finite computation", "vertices": 2048,
            "live_words": sorted(remaining), "wall_roots": roots,
            "pruned_height": [[p, height[p]] for p in sorted(height)],
            "maximum_body_agreement": maximum, "unit_selectors": selectors,
            "least_maximum_witness": witness, "complete_successor": child,
            "orbit": [list(state) for state in observed], "first_game_exit": stop}


if __name__ == "__main__":
    certificate = produce()
    if "prefix" not in certificate:
        (HERE / "fixed-unit-word-exclusion.json").write_text(json.dumps(certificate, indent=2) + "\n")
        report = verify_exclusion(certificate)
        (HERE / "fixed-unit-word-exclusion-verification.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({key: value for key, value in report.items() if key != "pruned_height"}))
    else:
        report = verify(certificate)
        (HERE / "fixed-unit-word.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report))
