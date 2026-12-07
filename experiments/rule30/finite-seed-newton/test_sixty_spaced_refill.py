import unittest

from sixty_spaced_refill import audit


class SixtySpacedRefillTest(unittest.TestCase):
    def test_second_append_cannot_repeat_the_refill_or_delay_capture(self):
        report = audit()
        self.assertEqual(report["failed_inequality"], [3, 5])
        self.assertEqual(report["actual_unit_increment"], 0)
        self.assertEqual(report["first_deciding_endpoint"], 23)
        self.assertEqual(report["profile_difference_indices"], [])
        self.assertLess(report["initial_guard"], report["first_future_added_cell"])
        self.assertEqual(report["maximum_earlier_cap_guard"], report["initial_guard"])
        self.assertEqual(report["complete_child_width_at_exit"], 165)


if __name__ == "__main__":
    unittest.main()
