import unittest

from post_control_exit_budget import first_exit
from retained_double_family import CORE, audit
from unit_deletion_signature import independent


class RetainedDoubleFamilyTest(unittest.TestCase):
    def test_adjacent_doubles_keep_proper_survivors_and_a_sealed_capture(self):
        report = audit()
        self.assertEqual((report["capture"], report["core_guard"]), (25, 131))
        self.assertEqual(report["unit_source_heights"], [0, 3, 2])
        self.assertTrue(report["certified_all_relays"])
        doubles = [event for event in report["events"] if event["kind"] == "double"]
        self.assertEqual([event["source"] for event in doubles], [1, 2])
        self.assertEqual([event["proper_survivor"] for event in doubles], ["336507429602"] * 2)
        self.assertLessEqual(first_exit(independent(CORE | (1 << 131), 25)), 25)
