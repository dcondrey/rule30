from __future__ import annotations

from dataclasses import replace
import unittest

from defect_rank import core_step
from drift_returns import (
    build_drift, dimensions, spatial_predecessor, verify_drift,
    verify_negative_step, verify_return,
)
from survivors import StateBudget


class DriftReturnTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.graphs = {change: build_drift(1, change) for change in (-1, 0, 1, 2)}

    def test_characteristic_drift_is_not_given_a_unique_predecessor(self) -> None:
        with self.assertRaisesRegex(ValueError, "characteristic"):
            dimensions(7, 4)
        self.assertEqual(dimensions(7, 3), (28, 21, 56))
        self.assertEqual(dimensions(7, 5), (28, 35, 63))
        for periods, change in ((0, 0), (True, 0), (1, True), (1, 0.0)):
            with self.assertRaises(ValueError):
                dimensions(periods, change)

    def test_budget_boundary_is_an_unfinished_graph(self) -> None:
        with self.assertRaises(StateBudget):
            build_drift(1, 0, 255)
        for limit in (256, 257):
            self.assertEqual(build_drift(1, 0, limit), self.graphs[0])
        with self.assertRaises(StateBudget):
            build_drift(3, 0)

    def test_complete_graphs_against_numbered_rule(self) -> None:
        bounds = {-1: 7, 0: 5, 1: 13, 2: 10}
        for change, graph in self.graphs.items():
            checked = verify_drift(graph)
            self.assertEqual(checked["excluded_common_core_prefix_width"], bounds[change])
        self.assertEqual(verify_negative_step()["minus_one_drift_excluded_common_core_prefix_width"], 2)

    def test_changed_and_incomplete_induction_certificates_are_rejected(self) -> None:
        graph = self.graphs[1]
        branch = next(i for i, (_, depth, _) in enumerate(graph.depths) if depth == 1)
        records = list(graph.depths)
        state, depth, phase = records[branch]
        records[branch] = state, depth + 1, phase
        with self.assertRaises(AssertionError):
            verify_drift(replace(graph, depths=tuple(records)))
        with self.assertRaises(AssertionError):
            verify_drift(replace(graph, depths=graph.depths[:branch] + graph.depths[branch + 1:]))
        records[branch] = state, depth, (phase + 1) % 7
        with self.assertRaises(AssertionError):
            verify_drift(replace(graph, depths=tuple(records)))

    def test_sharp_regeneration_and_consumption_witnesses(self) -> None:
        for change, core, bound in ((-1, 0, 2), (0, 66, 5), (1, 562918, 13), (2, 2490342, 10)):
            for layers in ((1, 3, 9) if change == -1 else (0, 1, 3, 9)):
                result = verify_return(core, layers, self.graphs[change], bound)
                self.assertEqual(result["common_core_prefix_width"], bound - 1)
            actual_change, after = core_step(core)
            self.assertEqual(actual_change, change)
            difference = core ^ after
            for width in (bound - 1, bound, bound + 1):
                self.assertEqual(bool(difference & ((1 << width) - 1)), width >= bound)

    def test_two_block_regenerative_return_is_bounded(self) -> None:
        graph = build_drift(2, 1)
        self.assertEqual(verify_drift(graph)["excluded_common_core_prefix_width"], 9)
        self.assertEqual(verify_return(30602, 3, graph, 9)["common_core_prefix_width"], 8)

    def test_return_check_retains_quietness_and_actual_counter_change(self) -> None:
        with self.assertRaises(AssertionError):
            verify_return(66, 1, self.graphs[1], 13)
        with self.assertRaises(AssertionError):
            verify_return(0, 0, self.graphs[-1], 2)
        with self.assertRaises(ValueError):
            spatial_predecessor(256, 1, 0)


if __name__ == "__main__":
    unittest.main()
