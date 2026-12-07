import unittest

from latest_unit_excursion import audit


class LatestUnitExcursionTest(unittest.TestCase):
    def test_completed_excursion_repeats_debt_and_full_unit_function(self):
        result = audit()
        self.assertEqual([row[1] for row in result["excursion_states"]], [1, 0, 0, 0, 0, 1])
        self.assertEqual(result["latest_unit_sources"], [3, 14])
        self.assertEqual(result["truth_C"], [[0] * 15 + [1]] * 2)
        self.assertNotEqual(*result["truth_B_at_endpoints"])
        self.assertEqual(result["unit_counts_at_endpoints"], [1, 2])
        self.assertEqual(result["contrast"]["control_unit_values"], [1, 0])
        self.assertEqual(result["original_first_exit"], ["negative", 22])


if __name__ == "__main__":
    unittest.main()
