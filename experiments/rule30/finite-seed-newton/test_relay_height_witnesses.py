import unittest

from post_control_exit_budget import first_exit
from relay_height_witnesses import audit, lift
from unit_deletion_signature import independent


class RelayHeightWitnessesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = audit()

    def test_core9_repeat_has_a_real_proper_survivor_at_every_sufficient_buffer(self):
        self.assertEqual(self.report["unpaid_cores"], [])
        case = next(case for case in self.report["families"] if case["core"] == 9)
        cut = next(cut for cut in case["bad_cuts"] if cut["cut"] == 6)
        self.assertEqual(cut["minimum_original_buffer"], 1)
        self.assertEqual(cut["proper_body_witness"]["row"], 1)
        for relays in (1, 9):
            proper, original = lift(1, relays), lift(9, relays)
            self.assertNotEqual(proper, original)
            self.assertEqual(proper & original, proper)
            self.assertIsNone(first_exit(independent(proper, 6)))

    def test_the_virtual_stream_keeps_the_unit_after_unbuffered_negative_debt(self):
        case = next(case for case in self.report["families"] if case["core"] == 4386)
        self.assertEqual(case["capture"], 28)
        self.assertEqual(case["unit_sources"], [3, 14, 25])
        self.assertEqual(case["states_through_capture"][25][0], -1)
        buffered = independent(lift(4386, 1), 26)
        self.assertIsNone(first_exit(buffered))
        self.assertEqual([buffered[k][0] for k in (25, 26)], [0, 1])
