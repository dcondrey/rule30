import contextlib
import io
import unittest

from burst_credit_refill import audit
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent


class BurstCreditRefillTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            cls.far = audit()
            cls.near = audit(near=True)

    def test_the_delayed_bit_preserves_earned_credit_but_not_extinction(self):
        self.assertEqual(self.far["preserved_burst_guard"], 47)
        self.assertEqual(self.far["base_stop"]["initial_guard"], 73)
        for case in self.far["cases"]:
            self.assertTrue(case["preserves_burst"])
            self.assertFalse(case["extinction_observed"])
            expected_exit = 29 if case["bit"] == 49 else 13
            self.assertEqual((case["first_exit"], case["exit_kind"]), (expected_exit, "X"))

    def test_the_long_near_extension_retains_a_multi_deletion_survivor(self):
        self.assertEqual(self.near["sigma_budget_failure_bits"], [])
        self.assertEqual(self.near["current_debt_failure_bits"], [])
        self.assertEqual(self.near["height_failure_bits"], [])
        case = next(case for case in self.near["cases"] if case["bit"] == 33)
        row, proper = int(case["row"]), int(case["proper_survivor"])
        self.assertEqual(row, 8590065546)
        self.assertEqual(proper & row, proper)
        self.assertGreater((row ^ proper).bit_count(), 1)
        self.assertIsNone(first_exit(independent(proper, 35)))
        self.assertEqual(first_exit(independent(row, 36)), 36)
