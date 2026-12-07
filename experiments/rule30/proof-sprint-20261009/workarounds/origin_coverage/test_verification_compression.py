from __future__ import annotations

import json
import unittest
from fractions import Fraction
from itertools import product
from pathlib import Path

from extension_obstruction import delta, obstruction_screen
from verification_compression import decide, eliminate_zero_interiors, unfold, verify_potential
from verify_left_rank import word_inverse

HERE = Path(__file__).resolve().parent


class CompressionTests(unittest.TestCase):
    def test_normalization_boundary_exhausts_terminal_triples(self):
        expected = {
            (0, 0, 2): (3, (2, 0, 0)), (0, 2, 1): (10, (1, 0, 0)),
            (1, 0, 2): (2, (2, 0, 0)), (1, 2, 1): (11, (1, 0, 0)),
            (2, 0, 2): (2, (2, 0, 0)), (2, 1, 2): (7, (2, 0, 0)),
            (2, 2, 1): (9, (1, 0, 0)),
        }
        actual = {}
        for word in product(range(3), repeat=3):
            padded = word + (0, 0)
            if not word[-1] or any(padded[i:i + 2] in ((0, 1), (1, 1)) for i in range(4)):
                continue
            if any(padded[i:i + 3] == (2, 2, 0) for i in range(3)):
                continue
            preimages = [(q, word_inverse(word, q)[1]) for q in range(16) if word_inverse(word, q)[0] == 0]
            self.assertEqual(len(preimages), 1)
            actual[word] = preimages[0]
        self.assertEqual(actual, expected)

    def test_zero_interiors_preserve_all_dag_path_costs_and_lifts(self):
        edges = [[(1, 0, "a"), (2, 0, "b")], [(3, 0, "c")], [(3, 0, "d")],
                 [(4, 2, "e"), (5, -1, "f")], [(6, 0, "g")], [(6, 0, "h")], []]
        compressed = eliminate_zero_interiors(edges, [0], [6])

        def costs(graph, source, terminals):
            result = {0} if source in terminals else set()
            for target, cost, _ in graph[source]:
                result.update(cost + tail for tail in costs(graph, target, terminals))
            return result

        self.assertEqual(costs(edges, 0, {6}), {-1, 2})
        self.assertEqual(costs(compressed["edges"], compressed["starts"][0], set(compressed["terminals"])), {-1, 2})
        self.assertNotIn(1, compressed["portals"])
        self.assertNotIn(2, compressed["portals"])
        for source, outgoing in enumerate(compressed["edges"]):
            for (target, cost, letters), lift in zip(outgoing, compressed["lifts"][source]):
                current = compressed["portals"][source]
                total = 0
                for before, after, weight, letter in lift:
                    self.assertEqual(before, current)
                    self.assertIn((after, weight, letter), edges[before])
                    total += weight
                    current = after
                self.assertEqual(current, compressed["portals"][target])
                self.assertEqual(total, cost)
                self.assertEqual(tuple(edge[-1] for edge in lift), letters)

    def test_weighted_self_loop_is_not_erased(self):
        edges = [[(1, 0, 0)], [(2, 0, 1)], [(1, 0, 2), (2, 1, 0), (3, 0, 1)], []]
        compressed = eliminate_zero_interiors(edges, [0], [3])
        result = decide(compressed["edges"], compressed["starts"], compressed["terminals"], 0, 0, 100)
        self.assertEqual(result["status"], "positive_cycle")
        self.assertGreater(sum(edge[2] for edge in result["cycle"]), 0)

    def test_potential_terminal_boundary_at_exact_rational_limit(self):
        epsilon = Fraction(1, 10**30)
        edges = [[(1, Fraction(1), 2)], []]
        for displacement in (-epsilon, Fraction(0), epsilon):
            if displacement <= 0:
                verify_potential(edges, [0], [1], 0, -1 + displacement, 0, [0, 1])
            else:
                with self.assertRaises(ValueError):
                    verify_potential(edges, [0], [1], 0, -1 + displacement, 0, [0, 1])
        with self.assertRaises(ValueError):
            verify_potential(edges, [0], [1], 0, 0, 0, [0, 1])

    def test_decision_returns_literal_violation_and_exact_potential(self):
        edges = [[(1, 2, 0)], [(1, -1, 1), (2, -1, 2)], []]
        result = decide(edges, [0], [2], 0, 0, 1)
        self.assertEqual(result["status"], "verified")
        verify_potential(edges, [0], [2], 0, 0, 1, result["potential"])
        failed = decide(edges, [0], [2], 0, 0, 0)
        self.assertEqual(failed["status"], "violating_path")
        self.assertEqual(sum(edge[2] for edge in unfold(failed["path"])), 1)
        self.assertEqual(decide([], [], [], 0, 0, 0)["status"], "empty")

    def test_positive_cycle_with_delayed_exit_is_detected(self):
        edges = [[(1, 0, 0)], [(2, -3, 1)], [(1, 4, 2), (3, -100, 0)], []]
        result = decide(edges, [0], [3], 0, 0, 0)
        self.assertEqual(result["status"], "positive_cycle")
        cycle = result["cycle"]
        self.assertEqual(cycle[0][0], cycle[-1][1])
        self.assertGreater(sum(edge[2] for edge in cycle), 0)

    def test_domain_screen_rejects_null_and_wrong_sign_extensions(self):
        self.assertFalse(obstruction_screen([0, 0], [(None, None), (0, None)])["can_break_this_sum"])
        self.assertFalse(obstruction_screen([22, 5], [(0, None), (0, None)])["can_break_this_sum"])
        self.assertTrue(obstruction_screen([-3], [(0, None)])["can_break_this_sum"])
        self.assertFalse(obstruction_screen([-3], [(None, 0)])["can_break_this_sum"])
        epsilon = Fraction(1, 10**20)
        for displacement in (-epsilon, Fraction(0), epsilon):
            result = obstruction_screen([-3], [(0, Fraction(1, 3) + displacement)])
            self.assertEqual(result["can_break_this_sum"], displacement >= 0)
        with self.assertRaises(ValueError):
            obstruction_screen([-1], [(1, 0)])

    def test_complete_feature_differences_include_normalization(self):
        first = json.loads((HERE / "witness_structure_obstruction.json").read_text())["checks"]
        second = json.loads((HERE / "phase_refinement_obstruction.json").read_text())["checks"]
        coordinate = {"kind": "carry_coordinate", "control": 39, "carry": 13, "letter": 0}
        self.assertEqual([delta(coordinate, c) for c in first], [0, 0, 0, 0, -3, 0, 0, 0, 0, 0, 0])
        self.assertEqual(sum(delta(coordinate, c) for c in second), -3)
        self.assertEqual(sum(delta({"kind": "length"}, c) for c in first), 22)
        self.assertEqual(sum(delta({"kind": "zero_carry_zero"}, c) for c in first), -41)
        mutated = json.loads(json.dumps(first[0]))
        mutated["chain"][1].extend([0, 0])
        with self.assertRaises(ValueError):
            delta({"kind": "length"}, mutated)


if __name__ == "__main__":
    unittest.main()
