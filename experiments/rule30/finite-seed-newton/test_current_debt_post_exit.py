import unittest

from post_control_exit_budget import current_debt_check


class CurrentDebtPostExitTest(unittest.TestCase):
    def test_current_debt_is_observed_and_the_registered_extinction_nodes_obey_the_bound(self):
        report = current_debt_check()
        self.assertFalse(report["counter_found"])
        fixture = report["fixture"]
        self.assertEqual((fixture["initial_sigma"], fixture["extinction"],
                          fixture["debt_at_extinction"]), (5, 19, 3))
        self.assertEqual(fixture["post_extinction_units"], [20, 33, 44])
        self.assertIsNone(fixture["first_failed_endpoint"])
        for case in report["node_cases"]:
            self.assertLessEqual(len(case["post_extinction_units"]), case["debt_at_extinction"] + 1)
