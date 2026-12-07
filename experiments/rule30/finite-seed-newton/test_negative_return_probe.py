import unittest

from negative_return_probe import audit


class NegativeReturnProbeTest(unittest.TestCase):
    def test_virtual_repayment_does_not_restore_prefix_survival(self):
        report = audit()
        self.assertEqual((report["minimized_row"], report["initial_sigma"]), (130, 1))
        self.assertEqual((report["first_game_exit"], report["first_nonnegative_return"]), (17, 21))
        self.assertEqual(report["return_transition"], [20, -1, 0])
        self.assertTrue(report["current_debt_nonnegative_and_no_X"])
        self.assertFalse(report["prefix_survival_at_return"])
        self.assertEqual(report["first_virtual_X"], 47)
