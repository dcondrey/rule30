"""Exact context-dependent pair rewriting directly on the section SLP.

One pass is a 32-state finite transduction (8 incoming residues times
empty/A/B/C pending letter). No expanded-word scan or convergence loop.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
import time

from p3_dyadic_sections import SectionSLP, independent_center, state_value, word_value


WORDS = tuple("".join(p) for p in itertools.product("ABC", repeat=2))


def pair_table():
    """144 small evaluations certify the complete low-three-bit table.

    Same-length pairs differ only below bit4. Both completions of input
    bit3 are compared, so every higher input tail is retained exactly.
    """
    images = {(word, x): word_value(word, x) for word in WORDS for x in range(16)}
    result, classes = {}, {}
    for residue in range(8):
        buckets = {}
        for word in WORDS:
            signature = images[word, residue], images[word, residue+8]
            buckets.setdefault(signature, []).append(word)
        classes[residue] = list(buckets.values())
        for words in buckets.values():
            representative = min(words)
            for word in words:
                result[residue, word] = representative
    return result, classes


TABLE, CLASSES = pair_table()


def single_letter_canonical(word, residue):
    result = []
    for letter in word:
        result.append("B" if letter == "C" and residue & 1 else letter)
        residue = state_value(letter, residue) & 7
    return "".join(result)


class PairNormalizer:
    def __init__(self, arena):
        self.arena = arena
        self.cache = {}
        self.requests = 0
        self.misses = 0
        self.leaf_steps = 0
        self.normalizations = 0
        self.changed_pair_occurrences = 0
        self.genuine_pair_occurrences = 0
        self.changed_final_letters = 0

    def _transduce(self, node, residue, pending):
        self.requests += 1
        key = node, residue, pending
        if key in self.cache:
            return self.cache[key]
        self.misses += 1
        left, right, _, _, letter = self.arena.nodes[node]
        identity = self.arena.leaves["I"]
        if letter is not None:
            self.leaf_steps += 1
            if letter == "I":
                result = identity, residue, pending, 0, 0
            elif pending is None:
                result = identity, residue, letter, 0, 0
            else:
                word = pending+letter
                replacement = TABLE[residue, word]
                following = word_value(word, residue) & 7
                assert following == word_value(replacement, residue) & 7
                output = self.arena.concat(self.arena.leaves[replacement[0]],
                                           self.arena.leaves[replacement[1]])
                changed = int(word != replacement)
                genuine = int(replacement != single_letter_canonical(word, residue))
                result = output, following, None, changed, genuine
        else:
            out1, middle, carried, changed1, genuine1 = self._transduce(left, residue, pending)
            out2, following, carried, changed2, genuine2 = self._transduce(right, middle, carried)
            result = (self.arena.concat(out1, out2), following, carried,
                      changed1+changed2, genuine1+genuine2)
        self.cache[key] = result
        return result

    def normalize(self, node, incoming_zero=0):
        """Preserve the full output for every input x == incoming_zero (mod8).

        Default0 handles the remaining singleton zero tail. Only one
        disjoint-pair pass is applied. The return value is an SLP node ID.
        """
        assert 0 <= incoming_zero < 8
        self.normalizations += 1
        output, residue, pending, changed, genuine = self._transduce(node, incoming_zero, None)
        if pending is not None:
            replacement = "B" if pending == "C" and residue & 1 else pending
            self.changed_final_letters += int(replacement != pending)
            output = self.arena.concat(output, self.arena.leaves[replacement])
        assert self.arena.nodes[output][3] == self.arena.nodes[node][3]
        self.changed_pair_occurrences += changed
        self.genuine_pair_occurrences += genuine
        return output

    def statistics(self):
        return {
            "normalizations": self.normalizations,
            "transduction_requests": self.requests,
            "distinct_transduction_subqueries": self.misses,
            "leaf_transductions": self.leaf_steps,
            "changed_pair_occurrences": self.changed_pair_occurrences,
            "genuine_pair_occurrences_beyond_single_C_to_B": self.genuine_pair_occurrences,
            "changed_unpaired_final_letters": self.changed_final_letters,
        }


def query(n, rewrite):
    arena = SectionSLP()
    normalizer = PairNormalizer(arena)
    node = arena.power_a(n)
    for j in range(n+1):
        bit = int(j == 0)
        answer = bit ^ arena.nodes[node][2]
        if j < n:
            node = arena.section(node, bit)
            if rewrite:
                node = normalizer.normalize(node)
    return {
        "n": n, "rewrite": rewrite, "center": answer,
        "section_advances": n,
        "constructed_grammar_nodes": len(arena.nodes),
        "concat_requests": arena.concat_requests,
        "section_requests": arena.section_requests,
        "distinct_section_subqueries": arena.section_misses,
        "normalizer": normalizer.statistics(),
        "paid_distinct_section_and_transduction_subqueries": arena.section_misses+normalizer.misses,
    }


def controls():
    start = time.monotonic()
    # Independent bit-list implementation with explicit two-bit initial memory.
    def raw(letter, value, width):
        p, pp = {"A": (0, 0), "B": (0, 1), "C": (1, 0)}[letter]
        result = 0
        for j in range(width):
            bit = (value >> j) & 1
            result |= (bit ^ (p | pp)) << j
            p, pp = bit, p
        return result
    raw_checks = 0
    for word, x in itertools.product(WORDS, range(16)):
        value = x
        for letter in word:
            value = raw(letter, value, 8)
        assert value == word_value(word, x)
        raw_checks += 1
    table_checks = 0
    for residue, word in itertools.product(range(8), WORDS):
        replacement = TABLE[residue, word]
        for tail in (0, 1, 5, 19):
            x = residue+8*tail
            assert word_value(word, x) == word_value(replacement, x)
            table_checks += 1
    # All words through length4 are small transduction controls, not spacetime.
    transduction_checks = 0
    for length in range(5):
        for letters in itertools.product("ABC", repeat=length):
            arena = SectionSLP()
            node = arena.leaves["I"]
            for letter in letters:
                node = arena.concat(node, arena.leaves[letter])
            normalizer = PairNormalizer(arena)
            for residue in range(8):
                changed = normalizer.normalize(node, residue)
                word = "".join(letters)
                replacement = arena.flatten(changed)
                for tail in (0, 3):
                    x = residue+8*tail
                    assert word_value(word, x) == word_value(replacement, x)
                    transduction_checks += 1
    comparisons = []
    for n in (8, 17, 32):
        baseline, rewritten = query(n, False), query(n, True)
        assert baseline["center"] == rewritten["center"] == independent_center(n)
        comparisons.append({"baseline": baseline, "rewritten": rewritten})
    # A real internal cancellation in an actual section word.
    arena = SectionSLP()
    node = arena.power_a(8)
    for bit in (1, 0, 0, 0):
        node = arena.section(node, bit)
    normalizer = PairNormalizer(arena)
    changed = normalizer.normalize(node)
    example = {"original": arena.flatten(node), "rewritten": arena.flatten(changed),
               "zero_value": word_value(arena.flatten(node), 0),
               "normalizer": normalizer.statistics()}
    assert example["zero_value"] == word_value(example["rewritten"], 0)
    missing_guards = []
    for first, second in (("AC", "BA"), ("BC", "AA"), ("CB", "AA")):
        a, b = word_value(first, 0), word_value(second, 0)
        assert a != b
        missing_guards.append({"first": first, "second": second,
                               "input": 0, "first_output": a, "second_output": b})
    return {
        "schema": "rule30.p3-observable-rewrite-pairs.v1",
        "pair_equivalence_classes_by_residue_mod8": CLASSES,
        "table_construction_word_evaluations": 144,
        "independent_raw_memory_controls": raw_checks,
        "conditional_tail_controls": table_checks,
        "slp_transduction_controls": transduction_checks,
        "actual_seed_section_example": example,
        "unguarded_rewrite_falsifiers": missing_guards,
        "paid_query_comparisons": comparisons,
        "source_sha256": {
            Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "p3_dyadic_sections.py": hashlib.sha256(Path(__file__).with_name("p3_dyadic_sections.py").read_bytes()).hexdigest(),
        },
        "seconds": time.monotonic()-start,
        "scope": "Exact conditional all-tail pair identities and bounded-state SLP rewriting. All construction charged; no sublinear query algorithm follows.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("p3-observable-rewrite-pairs.json"))
    args = parser.parse_args()
    result = controls()
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"section_example": result["actual_seed_section_example"],
                      "seconds": result["seconds"], "sublinear_algorithm_proved": False}))


if __name__ == "__main__":
    main()
