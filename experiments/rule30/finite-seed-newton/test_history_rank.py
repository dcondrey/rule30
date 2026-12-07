from __future__ import annotations

from dataclasses import replace
import unittest

from defect_rank import normalize
from history_rank import (
    RELAY_COLUMNS, build_history, predecessor, repeat_column,
    verify_finite_strip, verify_history,
)
from supports import driven_supports
from survivors import StateBudget, cap_language, word
from verify import numbered_rows


class HistoryRankTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.graphs = {period: build_history(period) for period in range(1, 5)}

    def test_explicit_prefix_does_not_assume_an_unseen_zero_suffix(self) -> None:
        finite = cap_language()
        explicit = cap_language(finite_zero_suffix=False)
        self.assertTrue(finite.accepts(word(522)))
        self.assertFalse(explicit.accepts(word(522)))
        self.assertTrue(explicit.accepts(tuple((522 >> j) & 1 for j in range(14))))
        with self.assertRaises(ValueError):
            cap_language(finite_zero_suffix=1)

    def test_unique_predecessor_against_numbered_rule(self) -> None:
        length = 4
        for left in range(16):
            for center in range(16):
                before, repeated = predecessor(left, center, length)
                self.assertEqual(repeated, left)
                for phase in range(length):
                    gate = (4 * ((before >> phase) & 1)
                            + 2 * ((left >> phase) & 1)
                            + ((center >> phase) & 1))
                    desired = (left >> ((phase + 1) % length)) & 1
                    self.assertEqual((30 >> gate) & 1, desired)
                    self.assertNotEqual((30 >> (gate ^ 4)) & 1, desired)

    def test_relay_cycle_and_its_predecessors_at_every_checked_period(self) -> None:
        for period in range(1, 5):
            columns = tuple(repeat_column(column, period) for column in RELAY_COLUMNS)
            for position, center in enumerate(columns):
                left = columns[position - 1]
                self.assertEqual(predecessor(left, center, 4 * period),
                                 (columns[position - 2], left))

    def test_history_budget_boundary_is_an_unfinished_search(self) -> None:
        with self.assertRaises(StateBudget):
            build_history(1, 13)
        for limit in (14, 15):
            self.assertEqual(build_history(1, limit), self.graphs[1])
        for period in (0, 5, True):
            with self.assertRaises(ValueError):
                build_history(period)

    def test_independent_checker_rejects_changed_edge_or_rank(self) -> None:
        graph = self.graphs[2]
        verify_history(graph)
        edges = list(graph.edges)
        edges[0] = edges[0][1:]
        with self.assertRaises(AssertionError):
            verify_history(replace(graph, edges=tuple(edges)))
        ranks = list(graph.ranks)
        ranks[ranks.index(max(ranks))] = 0
        with self.assertRaises(AssertionError):
            verify_history(replace(graph, ranks=tuple(ranks)))

    def test_finite_periodic_strip_and_preconditions(self) -> None:
        seed = sum(2 << (7 * j) for j in range(3)) | (14 << 21)
        for period, graph in self.graphs.items():
            result = verify_finite_strip(seed, graph, 14 if period <= 2 else 7)
            self.assertEqual(len(result["history_path"]), result["repeated_prefix_bits"])
        result = verify_finite_strip(17087050, self.graphs[2], 6)
        self.assertEqual([self.graphs[2].ranks[state] for state in result["history_path"]],
                         [0, 0, 19, 18, 14, 5])
        with self.assertRaises(AssertionError):
            verify_finite_strip(seed, self.graphs[1], 22)
        with self.assertRaises(AssertionError):
            verify_finite_strip(2, self.graphs[2], 0)

    def test_normalized_return_exclusions_on_independent_finite_rows(self) -> None:
        finite = cap_language()
        for seed in range(2, 512, 4):
            rows = list(numbered_rows(seed, 16, (0, 0, 1, 1)))
            packed = [sum(bit << j for j, bit in enumerate(rows[4 * k])) for k in range(5)]
            initial_m, initial_core = normalize(seed)
            for period in range(1, 5):
                if any(row & 1 or finite.accepts(word(row)) for row in packed[:period + 1]):
                    continue
                width = max(self.graphs[period].ranks) + 7
                final_m, final_core = normalize(packed[period])
                self.assertNotEqual((initial_m, initial_core & ((1 << width) - 1)),
                                    (final_m, final_core & ((1 << width) - 1)))

    def test_history_states_agree_with_seeded_newton_supports(self) -> None:
        seed = sum(2 << (7 * j) for j in range(3)) | (14 << 21)
        graph = self.graphs[2]
        path = verify_finite_strip(seed, graph, 14)["history_path"]
        cone = driven_supports(seed, 8, (0, 0, 1, 1))
        for position, state in enumerate(path, 1):
            column = sum(cone.cell(time, position) << time for time in range(8))
            self.assertEqual(column, graph.states[state][1])


if __name__ == "__main__":
    unittest.main()
