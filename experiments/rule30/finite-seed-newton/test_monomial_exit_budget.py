import unittest

from monomial_exit_budget import audit


class MonomialExitBudgetTest(unittest.TestCase):
    def test_restricted_extinction_counts_an_early_unit_before_the_full_cut(self):
        report = audit()
        self.assertEqual((report["row"], report["sigma"]), ("36177034", 0))
        self.assertEqual(report["restricted_extinction"], 17)
        self.assertEqual(report["late_unit_sources"], [20, 33])
        self.assertEqual((report["first_failed_endpoint"], report["first_violated_inequality"]), (34, [2, 1]))
        self.assertEqual((report["first_game_exit"], report["exit_kind"]), (41, "negative"))
        self.assertEqual(report["unrestricted"]["extinction"], 29)
        self.assertEqual(report["unrestricted"]["late_units"], 1)
        self.assertFalse(report["unrestricted"]["violates"])
