"""Exact original-word rewrites and bounded tests of merger-fiber connectivity.

The local identities prove guard/history preservation at every word length.
Connectivity is tested only through original length seven and two updates.
No bound relating rewrite capacity to cumulative repeats is proved here.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from functools import cache
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, step
from lower_multiplicity_certificate import bulk

OUT = HERE / "rewrite-ancestry-certificate.json"
MAX_R, WALL_SECONDS = 7, 30


def text(w):
    return "".join(map(str, w))


def local_tables():
    ternary, binary = [], []
    for c, a, U, V in product((0, 1), repeat=4):
        for block in ((1-c, 2*a), (2+c, 2*a), (2+c, 2*a+1)):
            y, m1 = bulk(block, (1, c, 0))
            z, m2 = bulk(y, (U, V, 1))
            assert y == ((1 if block[0] == 1-c else 0), 3)
            assert m1 == (1, 1, a)
            assert z == (2*(U ^ V ^ 1) + (V ^ 1), 2*(U ^ V)+V)
            assert m2 == (U ^ V, V, 1)
            ternary.append({"c": c, "a": a, "U": U, "V": V, "block": text(block),
                            "first_output": text(y), "second_output": text(z),
                            "first_exit": m1, "second_exit": m2})
    for c, U, x in product((0, 1), (0, 1), range(4)):
        a, b = x >> 1, x & 1
        last_high, last_low = b & (1 ^ a), 1 ^ b
        for branch, block in enumerate(((1-c, 0, x), (c, 0, x ^ 1))):
            y, m1 = bulk(block, (1, c, 0))
            z, m2 = bulk(y, (U, 0, 1))
            assert y == ((1, 3) if branch == 0 else (2, 2)) + (2*last_high+last_low,)
            assert m1 == (last_high, last_low, a)
            assert z == (2*(U ^ 1)+1, 2*U, 2*(U ^ 1)+1)
            assert m2 == (U ^ 1, 1, last_high)
            binary.append({"c": c, "U": U, "x": x, "block": text(block),
                           "first_output": text(y), "second_output": text(z),
                           "first_exit": m1, "second_exit": m2})

    # Exhaust all two-symbol replacements whose first exit is unchanged and
    # whose second output/exit agrees for EVERY second running-bit pair.
    # This is a finite catalogue of a specified rule class, not all rewrites.
    crosses = []
    for memory in product((0, 1), repeat=3):
        groups = defaultdict(list)
        for block in product(range(4), repeat=2):
            y, m1 = bulk(block, memory)
            second = tuple(bulk(y, (U, V, memory[0]))
                           for U, V in product((0, 1), repeat=2))
            groups[m1, second].append((block, y))
        for group in groups.values():
            if len({y for _, y in group}) > 1:
                crosses.append((memory, tuple(block for block, _ in group)))
    expected = [((1, c, 0), ((1-c, 2*a), (2+c, 2*a), (2+c, 2*a+1)))
                for c, a in product((0, 1), repeat=2)]
    assert sorted(crosses) == sorted(expected)
    return {"ternary": ternary, "binary": binary,
            "complete_two_symbol_cross_image_groups": crosses}


@cache
def prefix_memories(prefix):
    y, m1 = bulk(prefix)
    _, m2 = bulk(y)
    return m1, m2


def neighbors(w, mode):
    """mode 0: old c=0 triple; 1: both triples; 2: add the binary rule."""
    for i in range(1, len(w)-1):
        m1, m2 = prefix_memories(w[:i])
        if m1[0] != 1 or m1[2] != 0:
            continue
        c = m1[1]
        if mode >= 1 or c == 0:
            a = w[i+1] >> 1
            options = ((1-c, 2*a), (2+c, 2*a), (2+c, 2*a+1))
            if w[i:i+2] in options:
                for block in options:
                    v = w[:i] + block + w[i+2:]
                    if v != w:
                        yield v, "ternary"
        if mode >= 2 and i+3 <= len(w) and m2[1] == 0 and w[i+1] == 0 and w[i] < 2:
            yield w[:i] + (w[i] ^ 1, 0, w[i+2] ^ 1) + w[i+3:], "binary"


def partition(words, first_images, endpoints, mode):
    parent = {w: w for w in words}

    def find(w):
        if parent[w] != w:
            parent[w] = find(parent[w])
        return parent[w]

    def union(w, v):
        assert endpoints[w] == endpoints[v]
        parent[find(w)] = find(v)

    representatives = {}
    for w in words:
        image = first_images[w]
        if image in representatives:
            union(w, representatives[image])
        representatives[image] = w
    edges = Counter()
    for w in words:
        for v, kind in neighbors(w, mode):
            assert v in parent, (w, v)
            union(w, v)
            edges[kind] += 1
    return {w: find(w) for w in words}, dict(edges)


def two_steps(w, oracle):
    tape, current = "", w
    first = None
    for j in range(2):
        result = oracle_step(current, oracle)
        assert result == step(current)
        if result is None:
            return None, j+1
        current, scalar = result
        tape += str(scalar)
        if j == 0:
            first = current
    return (first, (tape, current)), 2


def fixture_controls(oracle):
    small = json.loads((HERE / "blindmind-p1/exact-audit.json").read_text())
    ten = json.loads((HERE / "lower-multiplicity-certificate.json").read_text())
    fixtures = [(6, "1011100", list(small["unchanged_forcing_plateau"]["fixed_order_masks"])),
                (7, "0001101011", small["first_image_capacity_counterexample"]["all_original_ancestors"]),
                (10, ten["tape"], ten["all_originals"])]
    rows = []
    for r, tape, strings in fixtures:
        words = sorted(tuple(map(int, s)) for s in strings)
        first, endpoints = {}, {}
        for w in words:
            data, _ = two_steps(w, oracle)
            assert data is not None
            first[w], endpoints[w] = data
            current = w
            for scalar in tape:
                result = oracle_step(current, oracle)
                assert result is not None and result[1] == int(scalar)
                current = result[0]
        stages = []
        for mode in range(3):
            components, edges = partition(words, first, endpoints, mode)
            stages.append({"mode": mode,
                           "component_sizes": sorted(Counter(components.values()).values()),
                           "directed_rewrite_edges": edges})
        if r == 7:
            assert [row["component_sizes"] for row in stages] == [[6, 18, 36], [18, 42], [60]]
        assert stages[-1]["component_sizes"] == [len(words)]
        rows.append({"r": r, "tape": tape, "G": len(words), "stages": stages})
    return rows


def bounded_connectivity(oracle, started):
    rows, attempted, originals = [], 0, 0
    for r in range(1, MAX_R+1):
        first, endpoints, fibers = {}, {}, defaultdict(list)
        for lead in (2, 3):
            for tail in product(range(4), repeat=r-1):
                assert time.monotonic()-started < WALL_SECONDS, "Incomplete: time cap"
                original = (lead,)+tail
                originals += 1
                data, attempts = two_steps(original, oracle)
                attempted += attempts
                if data is None:
                    continue
                first[original], endpoints[original] = data
                fibers[data[1]].append(original)
        components, edges = partition(sorted(first), first, endpoints, 2)
        disconnected = []
        for (tape, endpoint), words in sorted(fibers.items()):
            classes = defaultdict(list)
            for w in words:
                classes[components[w]].append(w)
            if len(classes) > 1:
                disconnected.append({"tape": tape, "second_image": text(endpoint),
                                     "original_fiber_count": len(words),
                                     "component_sizes": sorted(map(len, classes.values())),
                                     "representatives": [text(min(c)) for c in classes.values()]})
        rows.append({"r": r, "legal_originals": 1 << (2*r-1), "two_step_originals": len(first),
                     "two_step_fibers": len(fibers), "directed_rewrite_edges": edges,
                     "disconnected_fibers": disconnected})
        if disconnected:
            break  # A failure is retained; this is not an assumed theorem.
    return {"max_original_length": MAX_R, "temporal_depth": 2,
            "tested_originals": originals, "oracle_checked_attempts": attempted,
            "rows": rows, "all_length_connectivity_proved": False}


def main():
    started = time.monotonic()
    oracle = load_oracle()
    local = local_tables()
    fixtures = fixture_controls(oracle)
    finite = bounded_connectivity(oracle, started)
    sources = (Path(__file__), HERE / "panel/cert33.py", HERE / "aperiodic_mortality_audit.py",
               HERE / "lower_multiplicity_certificate.py", HERE / "blindmind-p1/exact-audit.json",
               HERE / "lower-multiplicity-certificate.json")
    result = {"schema": "rule30.rewrite-ancestry-certificate.v1", "complete": True,
              "scope": {"local_guard_preserving_identities_proved": True,
                        "uniform_connectivity_proved": False, "repeat_rate_proved": False,
                        "period_two_excluded": False},
              "local_tables": local, "known_complete_history_classes": fixtures,
              "bounded_connectivity_test": finite,
              "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources}}
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "local_ternary_cases": len(local["ternary"]),
                      "local_binary_cases": len(local["binary"]),
                      "tested_originals": finite["tested_originals"],
                      "disconnected_fibers": sum(len(row["disconnected_fibers"]) for row in finite["rows"]),
                      "repeat_rate_proved": False,
                      "elapsed_seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()
