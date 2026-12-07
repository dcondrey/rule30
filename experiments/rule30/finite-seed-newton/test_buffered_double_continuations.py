import unittest

from post_control_exit_budget import first_exit
from relay_height_witnesses import lift
from retained_double_family import audit
from unit_deletion_signature import independent


class BufferedDoubleContinuationsTest(unittest.TestCase):
    def test_the_late_virtual_unit_is_retained_in_the_full_relay_family(self):
        core = 36177034
        report = audit(core)
        self.assertEqual((report["capture"], report["core_guard"]), (47, 198))
        self.assertEqual(report["unit_sources"], [0, 3, 20, 33, 44])
        self.assertEqual(report["unit_source_heights"], [0, 1, 1, 0, -1])
        self.assertLess(report["states"][41][0], 0)
        self.assertTrue(report["certified_all_relays"])
        self.assertEqual([event["proper_sigma"] for event in report["events"]], [0, 1])
        self.assertEqual(first_exit(independent(lift(core, 1), 47)), 47)
        extended = core | (1 << 198)
        self.assertLessEqual(first_exit(independent(lift(extended, 1), 47)), 47)
