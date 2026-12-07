"""Exact query-specific cone rewrites of Rule 30's ordered sections.

Unlike complete-map equivalence, the suffix rewrite only preserves the
specified output bit. The resulting half-width core is exact but still takes
floor(n/2) temporal steps. No sublinear algorithm is claimed.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from p3_dyadic_sections import SectionSLP, independent_center, word_value


def power(arena, letter, n):
    result = arena.leaves["I"]
    block = arena.leaves[letter]
    while n:
        if n & 1:
            result = arena.concat(result, block)
        n >>= 1
        if n:
            block = arena.concat(block, block)
    return result


def first_letter(arena, node):
    while arena.nodes[node][4] is None:
        node = arena.nodes[node][0]
    return arena.nodes[node][4]


def drop_first(arena, node, counts):
    counts["drop_first_node_visits"] += 1
    left, right, _, _, letter = arena.nodes[node]
    if letter is not None:
        assert letter != "I"
        return arena.leaves["I"]
    return arena.concat(drop_first(arena, left, counts), right)


def core_step(arena, node, odd, counts):
    """Q for an even remaining bit index, R for an odd one."""
    assert first_letter(arena, node) == "C"
    a = arena.nodes[node][2]
    first = arena.section(node, 0)
    b = arena.nodes[first][2]
    second = arena.section(first, 0)
    assert first_letter(arena, second) == "A"
    shortened = drop_first(arena, second, counts)
    final_letter = "C" if b else ("B" if odd and a else "A")
    result = arena.concat(shortened, arena.leaves[final_letter])
    assert first_letter(arena, result) == "C"
    assert arena.nodes[result][3] == arena.nodes[node][3]
    counts["core_steps"] += 1
    return result


def center_query(n, arena=None, normalizer=None):
    assert n >= 0
    arena = SectionSLP() if arena is None else arena
    counts = {"core_steps": 0, "drop_first_node_visits": 0,
              "normalizer_calls": 0}
    if n == 0:
        return 1, {"n": 0, "center": 1, **counts}
    half = n // 2
    node = power(arena, "C", half + 1)
    initial_nodes = len(arena.nodes)
    odd = bool(n & 1)
    iterations = half if odd else half - 1
    for _ in range(iterations):
        if normalizer is not None:
            node = normalizer(node)
            counts["normalizer_calls"] += 1
        node = core_step(arena, node, odd, counts)
    if normalizer is not None:
        node = normalizer(node)
        counts["normalizer_calls"] += 1
    if not odd:
        node = arena.section(node, 0)
    answer = arena.nodes[node][2]
    stats = {"n": n, "center": answer, "active_word_length": half + 1,
             "initial_grammar_nodes": initial_nodes,
             "constructed_grammar_nodes": len(arena.nodes),
             "section_requests": arena.section_requests,
             "distinct_section_subqueries": arena.section_misses,
             "concat_requests": arena.concat_requests,
             "zero_bit_section_advances": n - 1,
             **counts}
    return answer, stats


def literal_section(word, bit):
    """Independent explicit-word scan, using raw previous-input memories."""
    memory = {"A": (0, 0), "B": (0, 1), "C": (1, 0)}
    result = []
    for letter in word:
        previous, previous2 = memory[letter]
        output = bit ^ (previous | previous2)
        following = (bit, previous)
        result.append("C" if following[0] else ("B" if following[1] else "A"))
        bit = output
    return "".join(result)


def literal_core(word, odd):
    first = literal_section(word, 0)
    second = literal_section(first, 0)
    a = sum(letter != "A" for letter in word) % 2
    b = sum(letter != "A" for letter in first) % 2
    assert second[0] == "A"
    return second[1:] + ("C" if b else ("B" if odd and a else "A"))


def bit(x, m):
    return (x >> m) & 1


def verify():
    suffix_cases = 0
    for length in range(1, 4):
        for letters in itertools.product("ABC", repeat=length):
            word = "".join(letters)
            for x in range(16):
                # Checks all bits at or above the proved threshold at once.
                assert (word_value(word, x) ^ word_value("A" * length, x)) >> (2 * length) == 0
                suffix_cases += 1
    sharp = []
    for length in range(1, 9):
        word = "C" + "A" * (length - 1)
        assert bit(word_value(word, 0), 2 * length - 1) == 1
        assert word_value("A" * length, 0) == 0
        sharp.append({"suffix_length": length, "failing_bit": 2 * length - 1,
                      "original_word": word, "original_bit": 1, "replaced_bit": 0})
    core_cases = 0
    for length in range(2, 5):
        for rest in itertools.product("ABC", repeat=length - 1):
            word = "C" + "".join(rest)
            for odd in (False, True):
                rewritten = literal_core(word, odd)
                assert rewritten[0] == "C" and len(rewritten) == len(word)
                for tail in range(1, 4):
                    m = 2 * tail + int(not odd)
                    original = word_value(word + "A" * tail, 0)
                    reduced = word_value(rewritten + "A" * (tail - 1), 0)
                    assert bit(original, m) == bit(reduced, m - 2)
                    core_cases += 1
    controls = []
    for n in (0, 1, 2, 3, 4, 5, 6, 7, 16, 17, 32, 33, 64, 65):
        answer, stats = center_query(n)
        assert answer == independent_center(n)
        controls.append(stats)
    # A fixed integration test: actual context-dependent pair cancellation
    # inside the query cone, with its transduction cost charged separately.
    from p3_observable_rewrite_pairs import PairNormalizer
    integrated = []
    for n in (8, 17, 32):
        arena = SectionSLP()
        normalizer = PairNormalizer(arena)
        answer, stats = center_query(n, arena, normalizer.normalize)
        assert answer == independent_center(n)
        integrated.append({"query": stats, "normalizer": normalizer.statistics(),
                           "paid_distinct_section_and_transduction_subqueries":
                               arena.section_misses + normalizer.misses})
    return {"suffix_cases": suffix_cases, "sharp_threshold_witnesses": sharp,
            "coupled_core_cases": core_cases, "paid_query_controls": controls,
            "integrated_pair_normalizer_controls": integrated,
            "maximum_independent_query": 65}


def main():
    here = Path(__file__).resolve()
    result = {"schema": "rule30.p3-query-cone-rewrite.v1",
              "status": "Exact query-specific suffix rewrite and half-width recurrence; no sublinear bound",
              "verification": verify(),
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (here, here.with_name("p3_dyadic_sections.py"),
                                          here.with_name("p3_observable_rewrite_pairs.py"))},
              "all_length_proof": "See RESULTS-p3-query-cone-rewrite.md; finite controls validate implementation only.",
              "sublinear_algorithm_proved": False}
    path = here.with_name("p3-query-cone-rewrite.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "suffix_cases": result["verification"]["suffix_cases"],
                      "core_cases": result["verification"]["coupled_core_cases"],
                      "queries": len(result["verification"]["paid_query_controls"])}, indent=2))


if __name__ == "__main__":
    main()
