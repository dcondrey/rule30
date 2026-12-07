from __future__ import annotations

import json
from pathlib import Path
import unittest

from small_unit_bursts import audit


HERE = Path(__file__).resolve().parent


class SmallUnitBurstTests(unittest.TestCase):
    def test_sharp_complete_tail_bound(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "small-unit-bursts-verification.json").read_text()))
        self.assertEqual(report["shape_count"], 254)
        self.assertIsNone(report["counterexample"])
        self.assertEqual(report["maximum_unit_prehistory"], 3)
        cases = {case["terminal"]: case for case in report["cases"]}
        self.assertEqual([c for c in cases if len(cases[c]["chain"]) >= 3], [244])
        self.assertEqual([point["core"] for point in cases[244]["chain"]],
                         [244, 2022, 15754, 130954])
        self.assertIsNone(cases[244]["ending"]["parent"])
        self.assertEqual(cases[244]["ending"]["depth"], 4)
        self.assertIn(1, cases)
        self.assertIn(9, cases)
        self.assertEqual([point["core"] for point in cases[16]["chain"]], [16, 138])


if __name__ == "__main__":
    unittest.main()
