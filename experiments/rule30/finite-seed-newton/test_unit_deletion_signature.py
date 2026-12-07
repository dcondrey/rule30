from __future__ import annotations

import json
from pathlib import Path
import unittest

from unit_deletion_signature import audit


HERE = Path(__file__).resolve().parent


class UnitDeletionSignatureTests(unittest.TestCase):
    def test_independent_directions_fail_on_complete_admissible_histories(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "unit-deletion-signature-verification.json").read_text()))
        witnesses = {case["raw_row"]: case for case in report["witnesses"]}
        raw = witnesses[1154]
        self.assertEqual((raw["sigma"], raw["unit_source_indices"], raw["signatures"]),
                         (1, [6, 21], [7, 7]))
        self.assertEqual((raw["first_failed_endpoint"], raw["first_game_exit"]), (22, 29))
        minimal = witnesses[4386]
        self.assertEqual((minimal["sigma"], minimal["unit_source_indices"], minimal["signatures"]),
                         (0, [3, 14], [15, 15]))
        self.assertEqual((minimal["first_failed_endpoint"], minimal["first_game_exit"]), (15, 22))
        self.assertEqual((minimal["checked_rank"], minimal["checked_unit_count"]), (1, 2))
        self.assertEqual(minimal["unit_intervals"], [[0, 1], [0, 1]])
        original = witnesses[4454]
        self.assertEqual(original["signatures"], [31, 63, 63])
        self.assertEqual((original["first_failed_endpoint"], original["first_game_exit"]), (21, 23))
        self.assertEqual([case["historical_guard"] for case in report["witnesses"]], [130, 102, 109])
        self.assertEqual(len(report["extensions"]), 6)
        for cube in report["control_cubes"]:
            row = cube["source"]
            self.assertEqual(len(cube["cases"]), 1 << row.bit_count())
            self.assertEqual(cube["image"], [[0, 0], [1, 1]])
            self.assertTrue(all(case["unit_indicators"] == [int(case["submask"] == row)] * 2
                                for case in cube["cases"]))
        for minimization in report["minimizations"]:
            q = minimization["minimum_failing_submask"]
            for case in minimization["candidates"]:
                if case["raw_row"] != q and case["raw_row"] & q == case["raw_row"]:
                    self.assertIsNotNone(case["first_game_exit"])
                    self.assertIsNone(case["first_failed_endpoint"])


if __name__ == "__main__":
    unittest.main()
