"""Exact singleton queries through the itinerary-conjugate section automaton.

One quaternary zero section is literally Q, with no word cut or append.
The evaluator still performs a linear number of section advances. All
grammar construction and permutation composition are recorded.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import independent_center
from p3_query_cone_rewrite import literal_core


PERM = {"I": (0, 1, 2, 3), "A": (0, 3, 2, 1),
        "B": (1, 2, 3, 0), "C": (3, 2, 1, 0)}
PSI = ("A", "B", "C", "C")


class QuaternarySLP:
    def __init__(self):
        self.nodes = []
        self.lookup = {}
        self.sections = {}
        self.concat_requests = self.section_requests = 0
        self.permutation_entries = 0
        for letter in "IABC":
            self.nodes.append((None, None, PERM[letter], int(letter != "I"), letter))
        self.leaves = dict(zip("IABC", range(4)))

    def concat(self, left, right):
        self.concat_requests += 1
        if left == 0:
            return right
        if right == 0:
            return left
        key = left, right
        if key not in self.lookup:
            p, q = self.nodes[left][2], self.nodes[right][2]
            permutation = tuple(q[p[d]] for d in range(4))
            self.permutation_entries += 4
            self.lookup[key] = len(self.nodes)
            self.nodes.append((left, right, permutation,
                               self.nodes[left][3] + self.nodes[right][3], None))
        return self.lookup[key]

    def power(self, letter, exponent):
        assert exponent >= 0
        result, block = 0, self.leaves[letter]
        while exponent:
            if exponent & 1:
                result = self.concat(result, block)
            exponent >>= 1
            if exponent:
                block = self.concat(block, block)
        return result

    def section(self, node, digit):
        assert 0 <= digit < 4
        self.section_requests += 1
        key = node, digit
        if key in self.sections:
            return self.sections[key]
        left, right, permutation, _, letter = self.nodes[node]
        if letter is not None:
            result = 0 if letter == "I" else self.leaves[PSI[permutation[digit]]]
        else:
            first = self.section(left, digit)
            boundary = self.nodes[left][2][digit]
            second = self.section(right, boundary)
            result = self.concat(first, second)
        self.sections[key] = result
        return result

    def flatten(self, node):
        left, right, _, _, letter = self.nodes[node]
        if letter is not None:
            return "" if letter == "I" else letter
        return self.flatten(left) + self.flatten(right)

    def query(self, n):
        assert n >= 0
        if n == 0:
            return 1, {"n": 0, "zero_sections": 0}
        h, odd = n // 2, n & 1
        length, steps, bit = h + 1, h if odd else h - 1, 0 if odd else 1
        node = self.power("C", length)
        initial_nodes = len(self.nodes)
        for _ in range(steps):
            node = self.section(node, 0)
        digit = self.nodes[node][2][0]
        return (digit >> bit) & 1, {
            "n": n, "core_length": length, "zero_sections": steps,
            "requested_digit_bit": bit, "final_root_digit": digit,
            "initial_grammar_nodes": initial_nodes,
            "constructed_grammar_nodes": len(self.nodes),
            "concat_requests": self.concat_requests,
            "section_requests": self.section_requests,
            "distinct_section_contexts": len(self.sections),
            "permutation_entries_composed": self.permutation_entries,
            "word_cuts": 0, "word_appends": 0,
        }


def verify():
    q_controls = []
    for word in ("C", "CA", "CB", "CC", "CACA", "CCBCC", "CACACACAC"):
        arena = QuaternarySLP()
        node = 0
        for letter in word:
            node = arena.concat(node, arena.leaves[letter])
        current = word
        for k in range(6):
            assert arena.flatten(node) == current
            q_controls.append({"word": word, "k": k, "Q_word": current})
            current = literal_core(current, True)
            node = arena.section(node, 0)
    queries = []
    for n in (0, 1, 2, 8, 17, 32):
        value, stats = QuaternarySLP().query(n)
        assert value == independent_center(n)
        queries.append({"center": value, **stats})
    # The known fixed family gives a directed check of huge compressed input
    # handling. This performs one section, not an uncharged giant time jump.
    arena = QuaternarySLP()
    length = (1 << 40) + 3
    node = arena.power("A", length)
    assert arena.section(node, 0) == node
    return {"literal_Q_controls": q_controls, "actual_singleton_queries": queries,
            "huge_fixed_family": {"word": "A^((2^40)+3)", "length": length,
                                  "constructed_nodes": len(arena.nodes),
                                  "distinct_section_contexts": len(arena.sections),
                                  "section_is_same_node": True}}


def main():
    here = Path(__file__).resolve()
    result = {"schema": "rule30.p3-quaternary-section-query.v1", "verification": verify(),
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (here, here.with_name("p3_dyadic_sections.py"),
                                          here.with_name("p3_query_cone_rewrite.py"))},
              "scope": "Literal Q as one quaternary zero section, with no cuts or appends. Linear number of advances; no sublinear singleton algorithm.",
              "sublinear_algorithm_proved": False}
    here.with_name("p3-quaternary-section-query.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "Q_controls": len(result["verification"]["literal_Q_controls"]),
                      "queries": result["verification"]["actual_singleton_queries"]}, indent=2))


if __name__ == "__main__":
    main()
