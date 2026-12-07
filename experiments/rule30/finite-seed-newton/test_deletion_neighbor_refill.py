import unittest

from deletion_neighbor_refill import audit


class DeletionNeighborRefillTest(unittest.TestCase):
    def test_an_admissible_irrelevant_deletion_creates_a_neighbor_and_captures(self):
        report = audit()
        self.assertEqual(report["unit_table"], [1, 1, 1, 0])
        self.assertEqual(report["neighbors_before"], [1, 3, 7])
        self.assertEqual(report["neighbors_after"], [1, 3, 7, 12])
        self.assertEqual(report["new_neighbors"], [12])
        self.assertEqual(report["lost_neighbors"], [])
        self.assertEqual(report["neighbor_count_increment"], 1)
        self.assertEqual(report["initial_ones_after"], report["initial_ones_before"] - 1)
        self.assertEqual([history["first_game_exit"] for history in report["histories"]], [6, 3])
        self.assertEqual(report["common_initial_guard"], 38)
        self.assertTrue(all(min(history["debt_record"]) == 0 for history in report["histories"]))


if __name__ == "__main__":
    unittest.main()
