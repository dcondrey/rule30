import unittest

from block_density_rank import audit


class BlockDensityRankTest(unittest.TestCase):
    def test_leading_interactions_and_captured_bulk_refills(self):
        report = audit()
        self.assertEqual([matrix["rank_over_Q"] for matrix in report["leading_matrices"]],
                         [1, 1, 2, 4, 8, 16])
        for witness in report["refill_witnesses"]:
            self.assertEqual(witness["first_unit_potential_increment"], 1)
            self.assertEqual(witness["first_X"], 23)
            self.assertTrue(witness["complete_numbered_replay"])
        for witness in report["excursion_witnesses"]:
            self.assertEqual(witness["endpoint_debts"], [1, 1])
            self.assertEqual(witness["width_increment"], 20)
            self.assertGreater(witness["potential_increment"], 0)
            self.assertGreaterEqual(witness["minimum_observed_potential"], 0)
            self.assertEqual(witness["first_X"], 23)
        self.assertEqual(report["constant_density_fixture"]["widths"], [13, 10, 21, 25, 29, 33, 30])
        self.assertEqual(report["constant_density_fixture"]["debts"], [0, 1, 0, 0, 0, 0, 1])


if __name__ == "__main__":
    unittest.main()
