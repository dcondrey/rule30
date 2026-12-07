"""Exact ordered sections of power nodes, with charged query construction.

A power is retained as a node with a binary exponent. Its section follows
the complete root-digit orbit, divides that exponent by the orbit length,
and retains the ordered return word and remainder. This is not an
asymptotic speedup: the present center evaluator still advances one digit
at a time, and the return-word family has not been proved to stay small.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import independent_center
from p3_quaternary_section_query import PERM, PSI, QuaternarySLP


class PowerSections:
    def __init__(self):
        # tag, children/parameters, root permutation, expanded word length
        self.nodes = []
        self.index = {}
        self.cache = {}
        self.section_requests = self.concat_requests = self.power_requests = 0
        self.permutation_entries = self.power_orbit_steps = 0
        self.division_operand_bits = self.exponent_arithmetic_bits = 0
        for letter in "IABC":
            self._intern(("leaf", letter), PERM[letter], int(letter != "I"))
        self.leaves = dict(zip("IABC", range(4)))

    def _intern(self, key, permutation, length):
        if key not in self.index:
            self.index[key] = len(self.nodes)
            self.nodes.append((key, permutation, length))
        return self.index[key]

    def concat(self, left, right):
        self.concat_requests += 1
        if left == 0:
            return right
        if right == 0:
            return left
        if left == right:
            return self.power(left, 2)
        key = ("concat", left, right)
        if key in self.index:
            return self.index[key]
        p, q = self.nodes[left][1], self.nodes[right][1]
        self.permutation_entries += 4
        return self._intern(key, tuple(q[p[d]] for d in range(4)),
                            self.nodes[left][2] + self.nodes[right][2])

    def power(self, base, exponent):
        assert exponent >= 0
        self.power_requests += 1
        if base == 0 or exponent == 0:
            return 0
        if exponent == 1:
            return base
        key, p, length = self.nodes[base]
        if key[0] == "power":
            self.exponent_arithmetic_bits += key[2].bit_length() + exponent.bit_length()
            return self.power(key[1], key[2] * exponent)
        key = ("power", base, exponent)
        if key in self.index:
            return self.index[key]
        # Every root action is a permutation of four digits. Follow each
        # complete cycle; no large exponent or full word is expanded.
        out = []
        for digit in range(4):
            orbit = [digit]
            while p[orbit[-1]] != digit:
                orbit.append(p[orbit[-1]])
            self.power_orbit_steps += len(orbit)
            self.division_operand_bits += exponent.bit_length()
            out.append(orbit[exponent % len(orbit)])
        self.permutation_entries += 4
        self.exponent_arithmetic_bits += exponent.bit_length() + length.bit_length()
        return self._intern(key, tuple(out), length * exponent)

    def word(self, word):
        result = 0
        for letter in word:
            result = self.concat(result, self.leaves[letter])
        return result

    def section(self, node, digit):
        assert 0 <= digit < 4
        self.section_requests += 1
        cache_key = node, digit
        if cache_key in self.cache:
            return self.cache[cache_key]
        key, permutation, _ = self.nodes[node]
        if key[0] == "leaf":
            result = 0 if key[1] == "I" else self.leaves[PSI[permutation[digit]]]
        elif key[0] == "concat":
            left, right = key[1:]
            first = self.section(left, digit)
            boundary = self.nodes[left][1][digit]
            result = self.concat(first, self.section(right, boundary))
        else:
            base, exponent = key[1:]
            p = self.nodes[base][1]
            orbit = [digit]
            while p[orbit[-1]] != digit:
                orbit.append(p[orbit[-1]])
            self.power_orbit_steps += len(orbit)
            self.division_operand_bits += exponent.bit_length()
            quotient, remainder = divmod(exponent, len(orbit))
            prefix = cycle = 0
            for i in range(len(orbit) if quotient else remainder):
                cycle = self.concat(cycle, self.section(base, orbit[i]))
                if i + 1 == remainder:
                    prefix = cycle
            result = self.concat(self.power(cycle, quotient), prefix)
        self.cache[cache_key] = result
        return result

    def flatten(self, node):
        key = self.nodes[node][0]
        if key[0] == "leaf":
            return "" if key[1] == "I" else key[1]
        if key[0] == "concat":
            return self.flatten(key[1]) + self.flatten(key[2])
        return self.flatten(key[1]) * key[2]

    def metadata_bits(self):
        """Logical integer payload, not a Python allocation/bit-time estimate."""
        total = 0
        for key, _, length in self.nodes:
            total += max(1, length.bit_length()) + 8  # four two-bit images
            for value in key[1:]:
                if isinstance(value, int):
                    total += max(1, value.bit_length())
        return total

    def query(self, n):
        assert n >= 0
        if n == 0:
            return 1, {"n": 0, "zero_sections": 0}
        h, odd = n // 2, n & 1
        steps, bit = (h, 0) if odd else (h - 1, 1)
        node = self.power(self.leaves["C"], h + 1)
        initial_nodes = len(self.nodes)
        for _ in range(steps):
            node = self.section(node, 0)
        digit = self.nodes[node][1][0]
        return (digit >> bit) & 1, {
            "n": n, "zero_sections": steps, "core_length": h + 1,
            "initial_nodes": initial_nodes, "constructed_nodes": len(self.nodes),
            "power_nodes": sum(node[0][0] == "power" for node in self.nodes),
            "distinct_section_contexts": len(self.cache),
            "section_requests": self.section_requests,
            "concat_requests": self.concat_requests, "power_requests": self.power_requests,
            "permutation_entries_composed": self.permutation_entries,
            "power_orbit_steps": self.power_orbit_steps,
            "division_operand_bits": self.division_operand_bits,
            "exponent_arithmetic_operand_bits": self.exponent_arithmetic_bits,
            "logical_node_metadata_bits": self.metadata_bits(),
            "final_root_digit": digit,
        }


def literal_section(word, digit):
    """Independent arithmetic root permutations and literal ordered seam."""
    answer = []
    for letter in word:
        digit = (-digit if letter == "A" else digit + 1 if letter == "B" else 3 - digit) % 4
        answer.append("ABCC"[digit])
    return "".join(answer), digit


def verify():
    controls = []
    for word in ("A", "B", "C", "CA", "CB", "BC", "AC", "CBCCBCAA"):
        for exponent in (0, 1, 2, 3, 5, 8):
            arena = PowerSections()
            node = arena.power(arena.word(word), exponent)
            for digit in range(4):
                expected, output = literal_section(word * exponent, digit)
                result = arena.section(node, digit)
                assert arena.flatten(result) == expected
                assert arena.nodes[node][1][digit] == output
            controls.append({"word": word, "exponent": exponent})
    # A literal nested power/concat check exercises actual child boundaries.
    arena = PowerSections()
    ca = arena.power(arena.word("CA"), 5)
    mixed = arena.concat(ca, arena.power(arena.word("BC"), 3))
    node = arena.power(mixed, 7)
    literal = ("CA" * 5 + "BC" * 3) * 7
    for digit in range(4):
        expected, output = literal_section(literal, digit)
        assert arena.flatten(arena.section(node, digit)) == expected
        assert arena.nodes[node][1][digit] == output
    queries = []
    for n in (0, 1, 2, 8, 17, 32):
        arena = PowerSections()
        value, stats = arena.query(n)
        old_value, old = QuaternarySLP().query(n)
        assert value == old_value == independent_center(n)
        queries.append({"center": value, **stats,
                        "binary_concat_baseline_nodes": old.get("constructed_grammar_nodes", 4)})
    arena = PowerSections()
    exponent = 10**30 + 1
    original = arena.power(arena.leaves["C"], exponent)
    section = arena.section(original, 0)
    expected = arena.concat(arena.power(arena.word("CA"), exponent // 2),
                            arena.leaves["C"])
    assert section == expected
    fixed = arena.power(arena.leaves["A"], exponent)
    assert arena.section(fixed, 0) == fixed
    huge = {"exponent": str(exponent), "exponent_bits": exponent.bit_length(),
            "identity": "section(C^(2m+1),0)=(CA)^m C",
            "constructed_nodes_including_A_control": len(arena.nodes),
            "distinct_section_contexts": len(arena.cache),
            "logical_node_metadata_bits": arena.metadata_bits()}
    return {"literal_power_controls": controls, "nested_power_control_length": len(literal),
            "actual_queries": queries, "huge_power_control": huge}


def main():
    here = Path(__file__).resolve()
    result = {"schema": "rule30.p3-power-node-sections.v1", "verification": verify(),
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                                (here, here.with_name("p3_quaternary_section_query.py"),
                                 here.with_name("p3_dyadic_sections.py"))},
              "scope": "Exact root-orbit exponent division with retained ordered return words. Linear section advances remain.",
              "sublinear_singleton_algorithm_proved": False}
    here.with_name("p3-power-node-sections.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "literal_power_controls": len(result["verification"]["literal_power_controls"]),
                      "actual_queries": result["verification"]["actual_queries"],
                      "huge_power_control": result["verification"]["huge_power_control"]}, indent=2))


if __name__ == "__main__":
    main()
