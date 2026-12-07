import unittest

from head_one_neighbor import audit


class HeadOneNeighborTest(unittest.TestCase):
    def test_head_deletion_retains_a_later_unit_in_an_admissible_original(self):
        result = audit()
        self.assertEqual(result["minimized_seed"], 33674)
        self.assertEqual(result["removed_during_minimization"], [])
        self.assertEqual(result["first_failed_unit_source"], 21)
        self.assertEqual(result["neighbors_at_first_failure"], [3, 7, 8, 9, 15])
        self.assertEqual(result["sigma"], 0)
        self.assertEqual(result["probe_sigma"], 0)
        original = result["original_states_through_registered_endpoint"]
        deleted = result["head_deleted_states_through_registered_endpoint"]
        self.assertEqual([original[21][0], original[22][0]], [1, 2])
        self.assertEqual([deleted[21][0], deleted[22][0]], [-3, -2])
        self.assertEqual(result["first_game_exit"], 24)
        self.assertEqual(result["historical_guard"], 117)

    def test_two_valid_unit_supports_leave_only_the_already_refuted_fixed_position(self):
        self.assertEqual(audit()["fixed_position_support_intersection"], [1])


if __name__ == "__main__":
    unittest.main()
