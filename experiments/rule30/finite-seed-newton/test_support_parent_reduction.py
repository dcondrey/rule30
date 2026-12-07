from __future__ import annotations

import json
from pathlib import Path
import unittest

from support_parent_reduction import audit


HERE = Path(__file__).resolve().parent


class SupportParentReductionTests(unittest.TestCase):
    def test_buffered_parent_lifts_and_support_conditions(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "support-parent-reduction-verification.json").read_text()))
        self.assertEqual(report["actual_support_counters"], [])
        cases = {case["raw_row"]: case for case in report["cases"]}
        wider = cases[4454]
        self.assertEqual(wider["canonical_parent"]["parent"], 33674)
        self.assertEqual((wider["child_ones"], wider["parent_ones"], wider["width_change"]), (6, 6, 3))
        self.assertTrue(wider["support_step_eligible"])
        self.assertEqual(wider["canonical_parent"]["surplus"], 1)
        self.assertEqual(wider["added_unit"], 1)
        blocked = cases[32778]
        self.assertEqual(blocked["canonical_parent"]["parent"], 2210)
        self.assertEqual((blocked["child_ones"], blocked["parent_ones"]), (3, 4))
        self.assertFalse(blocked["support_step_eligible"])
        self.assertEqual(cases[34]["canonical_parent"]["parent"], 2)
        double = cases[321026]
        self.assertEqual((double["canonical_parent"]["parent"],
                          double["canonical_parent"]["parent_change"],
                          double["canonical_parent"]["surplus"]), (2434186, 2, 1))
        self.assertEqual(double["added_unit"], 0)
        self.assertEqual(cases[1154]["repeated_intervals_at_6_and_21"], [[0, 1], [0, 1]])
        self.assertEqual(cases[18907394]["repeated_intervals_at_6_and_21"], [[2, 3], [2, 3]])
        lowerings = [case for case in report["buffer_lowerings"] if case["source"] == 18907394]
        self.assertTrue(lowerings)
        self.assertTrue(all(case["lowered_raw_row"] == 1154 and case["removed_ones"] == 2
                            and case["first_zero"] < case["endpoint"] for case in lowerings))


if __name__ == "__main__":
    unittest.main()
