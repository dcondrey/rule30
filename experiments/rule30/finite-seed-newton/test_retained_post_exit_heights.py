import unittest

from retained_post_exit_heights import audit
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent


class RetainedPostExitHeightsTest(unittest.TestCase):
    def test_extra_tail_ones_retain_the_base_as_a_proper_survivor_until_exit(self):
        report = audit()
        self.assertFalse(report["counter_found"])
        cylinder = next(case for case in report["cylinders"] if case["base"] == "34900836610")
        row, guard, stop = int(cylinder["base"]), cylinder["guard"], cylinder["first_game_exit"]
        extended = row | (85 << guard)
        self.assertGreaterEqual(guard, row.bit_length())
        self.assertNotEqual(row, extended)
        self.assertEqual(row & extended, row)
        self.assertIsNone(first_exit(independent(row, stop - 1)))
        self.assertLessEqual(first_exit(independent(extended, stop)), stop)
        base = next(case for case in report["cases"] if case["row"] == str(row))
        self.assertEqual(base["unit_start_heights"], [3, 2, 1])
