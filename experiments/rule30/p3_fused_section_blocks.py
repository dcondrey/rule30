"""Exact fused blocks of ordered binary sections, with explicit costs.

One transduction can consume an arbitrary finite input block. Its boundary
context is an explicitly materialized integer; every such context and its
bit width are charged. This is not a sublinear Rule 30 algorithm.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path

from p3_dyadic_sections import CHILDREN, SectionSLP, independent_center, state_value
from p3_query_cone_rewrite import literal_core, literal_section, power


class BlockSections:
    def __init__(self, arena):
        self.arena = arena
        self.actions = {}
        self.sections = {}
        self.action_requests = 0
        self.section_requests = 0
        self.leaf_actions = 0
        self.leaf_operand_bits = 0
        self.materialized_context_bits = 0
        self.largest_context_bits = 0
        self.cut_visits = 0

    def action(self, node, width, x):
        assert width > 0 and x >= 0 and x.bit_length() <= width
        self.action_requests += 1
        key = node, width, x
        if key in self.actions:
            return self.actions[key]
        self.materialized_context_bits += max(1, x.bit_length())
        self.largest_context_bits = max(self.largest_context_bits, x.bit_length())
        left, right, _, _, letter = self.arena.nodes[node]
        if letter is not None:
            y = state_value(letter, x)
            if y.bit_length() > width:
                y &= (1 << width) - 1
            self.leaf_actions += 1
            self.leaf_operand_bits += max(1, x.bit_length() + (2 if letter != "I" else 0))
        else:
            y = self.action(right, width, self.action(left, width, x))
        self.actions[key] = y
        return y

    def section(self, node, width, x):
        assert width > 0 and x >= 0 and x.bit_length() <= width
        self.section_requests += 1
        key = node, width, x
        if key in self.sections:
            return self.sections[key]
        left, right, _, _, letter = self.arena.nodes[node]
        if letter is not None:
            if letter == "I":
                following = "I"
            elif width == 1:
                following = CHILDREN[letter][x]
            elif x.bit_length() < width - 1:
                following = "A"
            else:
                # After two input bits the raw input memory has forgotten
                # the starting generator, regardless of the output prefix.
                top = (x >> (width - 2)) & 3
                following = "C" if top & 2 else ("B" if top & 1 else "A")
            result = self.arena.leaves[following]
        else:
            first = self.section(left, width, x)
            boundary = self.action(left, width, x)
            second = self.section(right, width, boundary)
            result = self.arena.concat(first, second)
        self.sections[key] = result
        return result

    def suffix(self, node, count):
        self.cut_visits += 1
        length = self.arena.nodes[node][3]
        assert 0 <= count <= length
        if count == 0:
            return node
        if count == length:
            return self.arena.leaves["I"]
        left, right, _, _, letter = self.arena.nodes[node]
        assert letter is None
        left_length = self.arena.nodes[left][3]
        if count >= left_length:
            return self.suffix(right, count - left_length)
        return self.arena.concat(self.suffix(left, count), right)

    def q_jump(self, node, k):
        """Literal identity: (U A^k)|_(0^(2k)) = A^k Q^k(U)."""
        if k < 0 or self.arena.nodes[node][3] == 0:
            raise ValueError("Q jumps require a nonempty word and k >= 0")
        if k == 0:
            return node
        expanded = self.arena.concat(node, power(self.arena, "A", k))
        transformed = self.section(expanded, 2 * k, 0)
        return self.suffix(transformed, k)

    def statistics(self):
        return {"action_requests": self.action_requests,
                "distinct_action_contexts": len(self.actions),
                "section_requests": self.section_requests,
                "distinct_section_contexts": len(self.sections),
                "explicit_leaf_actions": self.leaf_actions,
                "leaf_operand_bit_sum": self.leaf_operand_bits,
                "action_input_bit_sum": self.materialized_context_bits,
                "largest_explicit_context_bits": self.largest_context_bits,
                "prefix_cut_visits": self.cut_visits,
                "constructed_grammar_nodes": len(self.arena.nodes),
                "concat_requests": self.arena.concat_requests}


def query(n, block_width):
    assert n >= 0 and block_width > 0
    arena = SectionSLP()
    engine = BlockSections(arena)
    node = arena.power_a(n)
    consumed = blocks = 0
    while consumed <= n:
        width = min(block_width, n + 1 - consumed)
        x = int(consumed == 0)
        output = engine.action(node, width, x)
        blocks += 1
        if consumed + width == n + 1:
            answer = (output >> (width - 1)) & 1
            break
        node = engine.section(node, width, x)
        consumed += width
    return answer, {"n": n, "block_width": block_width,
                    "outer_blocks": blocks, "center": answer, **engine.statistics()}, engine


def build(arena, word):
    node = arena.leaves["I"]
    for letter in word:
        node = arena.concat(node, arena.leaves[letter])
    return node


def verify():
    local_cases = 0
    for letter, width in itertools.product("ABC", range(1, 6)):
        for x in range(1 << width):
            arena = SectionSLP()
            engine = BlockSections(arena)
            node = arena.leaves[letter]
            section = letter
            for j in range(width):
                section = literal_section(section, (x >> j) & 1)
            assert arena.flatten(engine.section(node, width, x)) == section
            for tail in (0, 3, 11):
                assert state_value(letter, x + (tail << width)) == (
                    engine.action(node, width, x)
                    + (state_value(section, tail) << width))
                local_cases += 1
    word_cases = 0
    for word in ("A", "C", "AB", "CA", "BCAC", "ABCCABCC"):
        for width, x in ((1, 1), (2, 0), (3, 5), (5, 19)):
            arena = SectionSLP()
            engine = BlockSections(arena)
            node = build(arena, word)
            expected = word
            for j in range(width):
                expected = literal_section(expected, (x >> j) & 1)
            assert arena.flatten(engine.section(node, width, x)) == expected
            word_cases += 1
    jump_cases = 0
    for word in ("CA", "CB", "CC", "CAC", "CACA", "CCBCC"):
        for k in (0, 1, 2, 3, 5):
            arena = SectionSLP()
            engine = BlockSections(arena)
            expected = word
            for _ in range(k):
                expected = literal_core(expected, True)
            result = engine.q_jump(build(arena, word), k)
            assert arena.flatten(result) == expected
            jump_cases += 1
    controls = []
    full_block_controls = []
    for n in (8, 17, 32):
        for width in (1, 2, 4, 8, n + 1):
            answer, stats, engine = query(n, width)
            assert answer == independent_center(n)
            controls.append(stats)
            if width == n + 1:
                x = 1
                count = n // 2
                for _ in range(count):
                    assert (engine.arena.leaves["A"], width, x) in engine.actions
                    x = state_value("A", x)
                assert stats["leaf_operand_bit_sum"] >= count * count + 2 * count
                full_block_controls.append({"n": n, "distinct_early_leaf_contexts": count,
                                            "verified_operand_bit_lower_bound": count * count + 2 * count})
    q_cost_controls = []
    for length, k in ((2, 3), (5, 8), (17, 16)):
        arena = SectionSLP()
        engine = BlockSections(arena)
        engine.q_jump(power(arena, "C", length), k)
        x = 0
        for j in range(k):
            letter = "C" if j < length else "A"
            assert (arena.leaves[letter], 2 * k, x) in engine.actions
            x = state_value(letter, x)
            assert x.bit_length() == 2 * (j + 1)
        assert engine.leaf_operand_bits >= k * (k + 1)
        q_cost_controls.append({"initial_word": "C^length", "length": length, "k": k,
                                "distinct_required_leaf_contexts": k,
                                "verified_operand_bit_lower_bound": k * (k + 1),
                                **engine.statistics()})
    # A huge symbolic k is allowed, and no width-bit zero buffer or modulus
    # is constructed. This known fixed-family control is not a Rule30 shortcut.
    length, k = (1 << 40) + 3, (1 << 36) + 7
    arena = SectionSLP()
    engine = BlockSections(arena)
    node = power(arena, "A", length)
    result = engine.q_jump(node, k)
    assert arena.nodes[result][3] == length
    todo, seen = [result], set()
    while todo:
        node = todo.pop()
        if node in seen:
            continue
        seen.add(node)
        left, right, _, _, letter = arena.nodes[node]
        if letter is None:
            todo.extend((left, right))
        else:
            assert letter == "A"
    huge = {"word": "A^length", "length": length, "k": k,
            "all_result_leaves_are_A": True, "no_expanded_word_or_zero_block": True,
            **engine.statistics()}
    return {"independent_local_section_cases": local_cases,
            "ordered_word_cases": word_cases, "literal_Q_jump_cases": jump_cases,
            "paid_query_controls": controls, "full_block_lower_bound_controls": full_block_controls,
            "Q_jump_lower_bound_controls": q_cost_controls,
            "huge_compressed_fixed_family": huge}


def main():
    here = Path(__file__).resolve()
    result = {"schema": "rule30.p3-fused-section-blocks.v1",
              "verification": verify(),
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (here, here.with_name("p3_dyadic_sections.py"),
                                          here.with_name("p3_query_cone_rewrite.py"))},
              "scope": "Exact block transduction and Q^k construction. Explicit boundary contexts are charged. No sublinear Rule30 algorithm.",
              "sublinear_algorithm_proved": False}
    path = here.with_name("p3-fused-section-blocks.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    v = result["verification"]
    print(json.dumps({"status": "PASS", "local_cases": v["independent_local_section_cases"],
                      "Q_jump_cases": v["literal_Q_jump_cases"],
                      "query_variants": len(v["paid_query_controls"]),
                      "huge_fixed_family": v["huge_compressed_fixed_family"]}, indent=2))


if __name__ == "__main__":
    main()
