import unittest

from delayed_control_refill import audit, late_degrees, near_extensions
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent


class DelayedControlRefillTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.far = audit()
        cls.near = near_extensions()
        cls.degrees = late_degrees()

    def test_exact_refill_and_sealed_far_exit(self):
        self.assertEqual((self.far["proper_guard"], self.far["base_guard"]), (45, 85))
        self.assertEqual((self.far["old_extinction"], self.far["new_extinction"],
                          self.far["extinction_increment"]), (12, 22, 10))
        self.assertTrue(self.far["all_exposed_exit_within_bound"])
        self.assertEqual(first_exit(independent(4386 | (1 << 85), 22)), 22)

    def test_near_extensions_finish_and_preserve_the_post_extinction_budget(self):
        self.assertTrue(self.near["all_near_exit_within_bound"])
        self.assertEqual(self.near["budget_failure_bits"], [])
        critical = next(case for case in self.near["near_cases"] if case["bit"] == 31)
        self.assertEqual((critical["proper_extinction"], critical["first_exit"],
                          critical["post_extinction_units"]), (22, 30, [22]))

    def test_a_negative_deletion_probe_remains_a_unit_in_the_late_degree_row(self):
        self.assertEqual(len(self.degrees["late_rows"]), 1)
        row = self.degrees["late_rows"][0]
        self.assertEqual((row["row"], row["source"], row["unit_ordinal"], row["degree"]),
                         ("2147488034", 22, 2, 4))
        probe = next(probe for probe in row["probes"] if probe["removed_bit"] == 12)
        self.assertEqual((probe["initial_sigma"], probe["source_debt"], probe["endpoint_debt"]),
                         (0, -2, -1))
        self.assertTrue(probe["unit"])
        self.assertNotIn(12, row["neighbor_columns"])
