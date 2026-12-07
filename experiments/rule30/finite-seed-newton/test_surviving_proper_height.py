import unittest

from surviving_proper_height import audit


class SurvivingProperHeightTest(unittest.TestCase):
    def test_the_proper_survivor_dies_before_its_full_virtual_core_captures(self):
        report = audit()
        self.assertEqual((report["initial_sigma"], report["normalized_core"]), (1, 937))
        self.assertEqual((report["observed_extinction"], report["debt_at_extinction"]), (29, 0))
        self.assertEqual(report["post_extinction_units"], [])
        self.assertEqual((report["first_game_exit"], report["exit_kind"]), (37, "negative"))
        certificate = report["core_certificate"]
        self.assertTrue(certificate["certified"])
        self.assertEqual(certificate["capture"], 54)
        self.assertEqual(certificate["unit_sources"], [6, 27, 40, 51])
        self.assertEqual(certificate["unit_start_heights"], [-1, -1, -2, -3])
