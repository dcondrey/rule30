from __future__ import annotations

import json
from pathlib import Path
import unittest

from immediate_unit_pair_replay import audit


HERE = Path(__file__).resolve().parent


class ImmediateUnitPairTests(unittest.TestCase):
    def test_capture_hypothesis_is_essential_and_guarded_death(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "immediate-unit-pair-verification.json").read_text()))
        self.assertEqual(report["seed"], 336507429606)
        self.assertEqual((report["width"], report["zero_gap"], report["word_endpoint"]), (39, 0, 3))
        self.assertEqual(report["capture_indicator_at_claimed_endpoint"], 0)
        self.assertEqual(report["orbit"][:4],
                         [[0, 336507429606], [1, 40631739530], [3, 41680870], [5, 38316]])
        self.assertEqual((report["first_game_exit"], report["exit_kind"]), (25, "X"))
        self.assertIsNone(report["exact_parent"])
        self.assertEqual(len(report["inverse_cases"]), 4)
        self.assertIsNone(report["first_unit_budget_failure"])
        cut = report["suffix_cut"]
        self.assertEqual((cut["start"], cut["child"], cut["child_width"], cut["width_drop"]),
                         (2, 41680870, 26, 13))
        self.assertFalse(cut["first_restoration_reduction_applies"])
        cylinder = report["death_cylinder"]
        self.assertEqual((cylinder["guard_cells"], cylinder["first_X"]), (131, 25))
        self.assertEqual([item["added_bit"] for item in cylinder["extensions"]], [131, 151])


if __name__ == "__main__":
    unittest.main()
