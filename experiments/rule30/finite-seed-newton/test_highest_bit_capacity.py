from __future__ import annotations

import json
from pathlib import Path
import unittest

from highest_bit_capacity import audit


HERE = Path(__file__).resolve().parent


class HighestBitCapacityTests(unittest.TestCase):
    def test_one_added_bit_unlocks_two_admissible_units(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "highest-bit-capacity-verification.json").read_text()))
        self.assertEqual(report["unresolved"], [])
        normal, raw = report["minimum_failures"]
        self.assertEqual((normal["base"], normal["child"], normal["added_bit"]), (290, 4386, 12))
        self.assertEqual((normal["base_sigma"], normal["child_sigma"]), (0, 0))
        self.assertEqual((normal["base_units"], normal["child_units"],
                          normal["first_failed_endpoint"]), (0, 2, 15))
        self.assertEqual((normal["base_exit"], normal["child_exit"]), (8, 22))
        self.assertEqual((raw["base"], raw["child"], raw["first_failed_endpoint"]), (130, 1154, 22))
        self.assertEqual((raw["base_sigma"], raw["child_sigma"]), (1, 1))
        histories = {case["raw_row"]: case for case in report["histories"]}
        self.assertEqual(histories[290]["double_source_indices"], [])
        self.assertEqual(histories[290]["exit_change"], -1)
        self.assertEqual(histories[358]["double_source_indices"], [])
        self.assertEqual(histories[358]["exit_change"], 0)
        self.assertEqual(histories[4454]["unit_source_indices"], [0, 5, 20])
        switches = {case["child"]: case for case in report["switches"]}
        self.assertEqual(switches[3814]["capacity_increment"], -1)
        self.assertEqual(switches[18907394]["capacity_increment"], 0)
        self.assertEqual(report["repeated_core9_intervals"], [
            {"raw_row": 1154, "intervals_at_6_and_21": [[0, 1], [0, 1]]},
            {"raw_row": 18907394, "intervals_at_6_and_21": [[2, 3], [2, 3]]}])


if __name__ == "__main__":
    unittest.main()
