from __future__ import annotations

import json
from pathlib import Path
import unittest

from shield_raw_unit_budget import audit


HERE = Path(__file__).resolve().parent


class ShieldRawUnitBudgetTests(unittest.TestCase):
    def test_all_buffers_reduce_to_the_completed_critical_prefixes(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "shield-raw-unit-budget-verification.json").read_text()))
        self.assertEqual(report["normalized_core_count"], 254)
        self.assertEqual(report["critical_endpoint_count"], 4801)
        self.assertEqual(report["failure_count"], 0)
        self.assertIsNone(report["witness"])
        cases = {case["core"]: case for case in report["cases"]}
        self.assertEqual(set(cases), {v for v in range(256) if v & 127 != 2})
        empty = cases[0]["worst_critical_case"]
        self.assertEqual((empty["sigma"], empty["raw_row"], empty["physical_width"]), (1, 2, 2))
        self.assertTrue(all(case["first_core_X"] <= 66 for case in cases.values()))
        images = report["negative_image_corollary"]
        self.assertEqual((images["source_count"], images["maximum_child_width"]), (192, 19))
        by_source = {case["source_core"]: case for case in images["instances"]}
        self.assertEqual(set(by_source), {v for v in range(256) if v & 3 != 2})
        empty_image = by_source[0]
        self.assertEqual((empty_image["raw_parent"], empty_image["child_core"],
                          empty_image["child_width"], empty_image["inherited_sigma0_unit_bound"]),
                         (2, 34, 6, 0))
        upper = by_source[129]
        self.assertEqual((upper["parent_width"], upper["child_width"],
                          upper["inherited_sigma0_unit_bound"]), (15, 19, 3))


if __name__ == "__main__":
    unittest.main()
