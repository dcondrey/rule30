from __future__ import annotations

import json
from pathlib import Path
import unittest

from counter_allowance_reduction import audit


HERE = Path(__file__).resolve().parent


class CounterAllowanceReductionTests(unittest.TestCase):
    def test_unit_predecessor_preserves_allowance_and_advances_threshold(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "counter-allowance-reduction-verification.json").read_text()))
        outside = [case for case in report["transfers"]
                   if case["change"] == 1 and not case["covered_by_104"]]
        self.assertEqual(len(outside), 1)
        case = outside[0]
        self.assertEqual((case["q"], case["p"]), (40631739530, 336507429606))
        self.assertEqual((case["q_width"], case["p_width"]), (36, 39))
        self.assertEqual((case["q_allowance"], case["p_allowance"]), (9, 9))
        self.assertEqual((case["unit_ends_q"], case["unit_ends_p"]),
                         ([11, 22], [1, 12, 23]))
        self.assertEqual(case["thresholds"][0]["old_endpoint"], 22)
        self.assertEqual(case["thresholds"][0]["new_endpoint"], 12)
        self.assertFalse(case["thresholds"][0]["is_actual_bank_violation"])
        sources = {source["raw_row"]: source for source in report["sources"]}
        self.assertEqual(sources[1154]["repeated_intervals_at_6_and_21"],
                         [[0, 1], [0, 1]])
        self.assertEqual(sources[18907394]["repeated_intervals_at_6_and_21"],
                         [[2, 3], [2, 3]])
        self.assertEqual(sources[3814]["first_game_exit"], 17)
        self.assertEqual(sources[130]["normalized_core"], 1)


if __name__ == "__main__":
    unittest.main()
