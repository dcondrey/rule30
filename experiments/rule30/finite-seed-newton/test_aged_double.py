from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from aged_double_exclusion import verify as verify_exclusion
from aged_double_witness import audit
from affine_rank_burial import verify as verify_affine


HERE = Path(__file__).resolve().parent


class AgedDoubleTests(unittest.TestCase):
    def test_complete_physical_predecessor_cones_exhaust_at_four(self):
        saved = json.loads((HERE / "aged-double-exclusion-verification.json").read_text())
        report = verify_exclusion(saved)
        self.assertEqual([len(level["parents"]) for level in report["levels"]], [369, 3072, 7808, 0])
        self.assertEqual(report["first_empty_depth"], 4)
        self.assertIn(476427, report["levels"][2]["parents"])

    def test_sharp_age_three_double_and_complete_capture(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "aged-double-witness-verification.json").read_text()))
        self.assertEqual((report["source"]["age"], report["successor"]["age"]), (3, 0))
        self.assertEqual(report["successor"]["potential"] - report["source"]["potential"], 2)
        self.assertEqual((report["exit_kind"], report["first_game_exit"]), ("X", 9))

    def test_exact_affine_obstruction_has_no_unit_to_charge(self):
        saved = json.loads((HERE / "affine-rank-burial-verification.json").read_text())
        report = verify_affine(saved)
        self.assertEqual(report["combined_vector"], [16, 0, 0, 0])
        self.assertEqual([point["units"] for point in report["states"]], [0, 0, 0, 0])
        broken = copy.deepcopy(saved)
        broken["states"][0]["age"] = 2
        with self.assertRaises(AssertionError):
            verify_affine(broken)


if __name__ == "__main__":
    unittest.main()
