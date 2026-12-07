import unittest

from late_pair_relay_family import CORE, audit
from post_control_exit_budget import first_exit
from relay_height_witnesses import lift
from unit_deletion_signature import independent


class LatePairRelayFamilyTest(unittest.TestCase):
    def test_unrestricted_controls_cover_every_bad_pair_and_keep_actual_sigmas(self):
        report = audit()
        case = report["family"]
        self.assertEqual((case["capture"], report["core_guard"]), (52, 215))
        self.assertEqual(case["unit_sources"], [0, 3, 11, 22, 39])
        self.assertEqual(case["unit_source_heights"], [0, 1, 1, 0, 0])
        self.assertTrue(case["certified_all_relays"])
        self.assertEqual([p["proper_sigma"] for p in case["pairs"]], [0, 1, 0])
        self.assertEqual(case["pairs"][-1]["proper_survivor"], "575145098")
        self.assertEqual((len(case["states"]), report["extension_first_game_exit"]), (53, 47))
        self.assertEqual(first_exit(independent(lift(CORE, 1), 52)), 52)
