import unittest

from admissibility_cube import audit, cube


class AdmissibilityCubeTest(unittest.TestCase):
    def test_admissible_unit_can_leave_every_control_survivor_unchanged(self):
        result = audit()
        first, second = result["unit_events"]
        self.assertEqual(first["surviving_masks"], [7, 9, 11, 15])
        self.assertEqual(first["first_violated_strict_inequality"], [4, 3])
        self.assertEqual(second["surviving_masks"], [15])
        self.assertEqual(second["preceding_consumption_source"], 10)
        self.assertFalse(second["whole_interval_plateau"])
        self.assertEqual(result["original_exit_kind"], "negative")

    def test_finite_exterior_controls_are_inactive_on_the_complete_observed_cube(self):
        base = cube(4386)
        for tail in (1, 3):
            extended = cube(4386 | (tail << 424))
            for initial, actual in zip(base["truth_B"], extended["truth_B"]):
                self.assertEqual(actual, initial * (1 << tail.bit_count()))


if __name__ == "__main__":
    unittest.main()
