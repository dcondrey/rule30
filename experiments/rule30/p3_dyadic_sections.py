"""Exact ordered-section SLP evaluator and dyadic affine falsifier for P3.

The evaluator constructs its grammar from n and charges its construction.
It makes n section advances, so no sublinear algorithm is claimed.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import time


PARITY = {"I": 0, "A": 0, "B": 1, "C": 1}
CHILDREN = {"I": ("I", "I"), "A": ("A", "C"),
            "B": ("A", "C"), "C": ("B", "C")}


def g(x):
    return x ^ ((x << 1) | (x << 2))


def state_value(state, x):
    if state == "I":
        return x
    y = g(x)
    if state == "B":
        y ^= 1
    elif state == "C":
        y ^= 3-2*(x & 1)
    else:
        assert state == "A"
    return y


def word_value(word, x):
    for letter in word:
        x = state_value(letter, x)
    return x


def valuation(x):
    return None if x == 0 else (x & -x).bit_length()-1


class SectionSLP:
    """Words list generators in chronological application order.

    A nonleaf is chronological concatenation left then right. Hash-consing
    checks exact tuples, and is not probabilistic function equality.
    """
    def __init__(self):
        self.nodes = []
        self.lookup = {}
        self.sections = {}
        self.concat_requests = 0
        self.section_requests = 0
        self.section_misses = 0
        self.leaf_visits = 0
        for letter in "IABC":
            self.nodes.append((None, None, PARITY[letter], int(letter != "I"), letter))
        self.leaves = dict(zip("IABC", range(4)))

    def concat(self, left, right):
        self.concat_requests += 1
        if left == self.leaves["I"]:
            return right
        if right == self.leaves["I"]:
            return left
        key = left, right
        if key not in self.lookup:
            self.lookup[key] = len(self.nodes)
            self.nodes.append((left, right, self.nodes[left][2] ^ self.nodes[right][2],
                               self.nodes[left][3]+self.nodes[right][3], None))
        return self.lookup[key]

    def power_a(self, n):
        result, block = self.leaves["I"], self.leaves["A"]
        while n:
            if n & 1:
                result = self.concat(result, block)
            n >>= 1
            if n:
                block = self.concat(block, block)
        return result

    def section(self, node, bit):
        self.section_requests += 1
        key = node, bit
        if key in self.sections:
            return self.sections[key]
        self.section_misses += 1
        left, right, _, _, letter = self.nodes[node]
        if letter is not None:
            self.leaf_visits += 1
            answer = self.leaves[CHILDREN[letter][bit]]
        else:
            answer = self.concat(self.section(left, bit),
                                 self.section(right, bit ^ self.nodes[left][2]))
        self.sections[key] = answer
        return answer

    def flatten(self, node):
        left, right, _, _, letter = self.nodes[node]
        if letter is not None:
            return "" if letter == "I" else letter
        return self.flatten(left)+self.flatten(right)

    def center(self, n):
        assert n >= 0
        node = self.power_a(n)
        initial_nodes = len(self.nodes)
        for j in range(n+1):
            bit = int(j == 0)
            answer = bit ^ self.nodes[node][2]
            if j < n:
                node = self.section(node, bit)
        return answer, {
            "n": n, "center": answer, "seed_input_bits_consumed": n+1,
            "section_advances": n, "initial_grammar_nodes": initial_nodes,
            "constructed_grammar_nodes": len(self.nodes),
            "concat_requests": self.concat_requests,
            "section_requests": self.section_requests,
            "distinct_section_subqueries": self.section_misses,
            "leaf_section_evaluations": self.leaf_visits,
            "precomputed_spacetime_or_table": False,
        }


def independent_center(n):
    live = {0}
    for t in range(n):
        live = {x for x in range(-t-1, t+2)
                if ((x-1 in live) ^ ((x in live) or (x+1 in live)))}
    return int(0 in live)


def local_mealy_certificate():
    rows = []
    def name(a, b):
        return "C" if a else ("B" if b else "A")
    for previous, previous2, bit in itertools.product((0, 1), repeat=3):
        state = name(previous, previous2)
        output = bit ^ (previous | previous2)
        following = name(bit, previous)
        assert output == bit ^ PARITY[state]
        assert following == CHILDREN[state][bit]
        rows.append([previous, previous2, bit, state, output, following])
    # A differs from B,C on input0; B differs from C on input00.
    witnesses = {"A_B": [0], "A_C": [0], "B_C": [0, 0]}
    for pair, bits in witnesses.items():
        u, v = pair.split("_")
        histories = []
        for state in (u, v):
            history = []
            for bit in bits:
                history.append(bit ^ PARITY[state])
                state = CHILDREN[state][bit]
            histories.append(history)
        assert histories[0] != histories[1]
    return {"raw_transitions": rows, "all_8_transitions_checked": True,
            "exact_quotient_states": 3, "distinguishing_inputs": witnesses}


def run():
    started = time.monotonic()
    controls = []
    for n in (0, 1, 2, 3, 8, 17, 32):
        arena = SectionSLP()
        answer, stats = arena.center(n)
        assert answer == independent_center(n)
        controls.append(stats)
    for state in "ABC":
        for bit, tail in itertools.product((0, 1), range(16)):
            x = bit+2*tail
            want = (bit ^ PARITY[state])+2*state_value(CHILDREN[state][bit], tail)
            assert state_value(state, x) == want
    arena = SectionSLP()
    node = arena.power_a(8)
    expected = ["C"*8, "BC"*4, "AC"*4, "ABCC"*2]
    substitutions = []
    for bit, want in zip((1, 0, 0, 0), expected):
        node = arena.section(node, bit)
        actual = arena.flatten(node)
        assert actual == want
        substitutions.append({"input_bit": bit, "word": actual})
    x, returns = 1, []
    mask = (1 << 64)-1
    exact_small = {}
    for t in range(1, 1025):
        x = g(x) & mask
        if t <= 8:
            exact_small[t] = x
        if t & (t-1) == 0:
            returns.append({"time": t, "precision_bits": 64, "low_word_hex": hex(x),
                            "first_changed_bit": valuation(x ^ 1)})
    assert exact_small[4] == 401 and exact_small[8] == 102849
    assert valuation(exact_small[4]-1) == 4
    assert valuation(exact_small[8]-1) == 6
    affine_checks = 0
    for a, b, z, k in itertools.product((-3, -1, 1, 3), (-1, 0, 2), (0, 1), (1, 2, 3)):
        values = [z]
        for _ in range(1 << (k+1)):
            values.append(a*values[-1]+b)
        first = values[1 << k]-z
        second = values[1 << (k+1)]-z
        factor = 1+pow(a, 1 << k)
        assert second == factor*first and valuation(factor) == 1
        if first:
            assert valuation(second) == valuation(first)+1
        affine_checks += 1
    # Every saved section is evaluated as a complete map on the zero tail.
    arena = SectionSLP()
    node = arena.power_a(8)
    sections = []
    for j in range(1, 17):
        node = arena.section(node, int(j == 1))
        zero_image = word_value(arena.flatten(node), 0)
        assert zero_image == exact_small[8] >> j
        assert zero_image.bit_length()-1 == 16-j
        sections.append({"consumed_seed_bits": j, "zero_tail_image": zero_image})
    assert len({r["zero_tail_image"] for r in sections}) == 16
    return {
        "schema": "rule30.p3-dyadic-sections.v1",
        "local_mealy_certificate": local_mealy_certificate(),
        "boundary_formula_recursion_controls": 96,
        "ordered_seed_substitutions_n8": substitutions,
        "paid_slp_query_controls": controls,
        "dyadic_seed_returns": returns,
        "affine_factorization_controls": affine_checks,
        "affine_isometric_conjugacy_falsifier": {
            "G4_seed": 401, "G8_seed": 102849,
            "return_depth4": 4, "return_depth8": 6,
            "affine_required_depth8": 5,
        },
        "distinct_zero_tail_sections_n8": sections,
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "seconds": time.monotonic()-started,
        "scope": "Exact section evaluator with all construction charged and n section advances. No sublinear algorithm or P3 lower bound. Finite return depths beyond the affine falsifier are observations only.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("p3-dyadic-sections.json"))
    parser.add_argument("--query", type=int,
                        help="Run the exact SLP evaluator on one nonnegative index")
    args = parser.parse_args()
    if args.query is not None:
        _, stats = SectionSLP().center(args.query)
        print(json.dumps(stats, indent=2))
        return
    result = run()
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"queries_checked": len(result["paid_slp_query_controls"]),
                      "mealy_transitions_checked": 8, "seconds": result["seconds"],
                      "sublinear_algorithm_proved": False}))


if __name__ == "__main__":
    main()
