import unittest

from ordinal_unit_witness import audit


class OrdinalUnitWitnessTest(unittest.TestCase):
    def test_the_second_one_fails_under_an_exact_initial_relay_lift(self):
        result = audit()
        self.assertEqual(result["left_original"], 4310274)
        self.assertEqual(result["left_deleted_position"], 8)
        self.assertEqual(result["left_unit_indicators"], [1, 1])
        self.assertEqual(result["left_original_interval"], [2, 3])
        self.assertEqual(result["left_probe_interval"], [-2, -1])

    def test_a_preserved_exterior_places_the_failed_highest_bit_at_a_later_right_ordinal(self):
        result = audit()
        self.assertEqual(result["right_deleted_position"], 12)
        self.assertEqual(result["right_reference_ordinal"], 1)
        self.assertEqual(result["right_unit_indicators"], [1, 1])
        self.assertEqual(result["right_original_guard"], 109)


if __name__ == "__main__":
    unittest.main()
