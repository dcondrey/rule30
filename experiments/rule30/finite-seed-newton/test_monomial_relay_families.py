import unittest

from monomial_relay_families import audit


class MonomialRelayFamiliesTest(unittest.TestCase):
    def test_all_bit_positions_and_relay_counts_receive_the_proved_cover(self):
        report = audit()
        self.assertEqual((report["empty_core_capture"], report["core_guard"]), (2, 18))
        self.assertEqual(len(report["families"]), 17)
        self.assertTrue(report["certified_all_monomials"])
        self.assertEqual(max(case["capture"] for case in report["families"]), 47)
        self.assertEqual(report["core_guards"]["0"], 177)
        self.assertEqual(max(report["core_guards"].values()), 177)
