import unittest

from consecutive_unit_gap import audit


class ConsecutiveUnitGapTest(unittest.TestCase):
    def test_the_baseline_bound_retains_repeated_unit_intervals(self):
        report = audit()
        self.assertEqual(report["gap_bound"], 18214697)
        self.assertEqual([(p["sources"], p["gain"]) for p in report["core9_pairs"]], [([6, 21], 0)])
        self.assertEqual([(p["sources"], p["gain"]) for p in report["4454_pairs"]],
                         [([0, 5], 0), ([5, 20], 0)])
        self.assertTrue(any(p["gain"] < 0 for p in report["pairs"]))
