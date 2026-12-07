from __future__ import annotations

import json
from pathlib import Path
import unittest

from surplus_ancestry import audit
from surplus_ancestry_certificate import verify


HERE = Path(__file__).resolve().parent


class SurplusAncestryTests(unittest.TestCase):
    def test_surplus_prefix_transfer_preserves_counter_excess(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "surplus-ancestry-verification.json").read_text()))
        self.assertEqual(report["initial_4454_ancestry"],
                         {"parent": 33674, "parent_change": 1,
                          "next_parent": None, "width_drop": -3})
        roots = [case for case in report["transfers"] if case["q_is_quiet_root"]]
        self.assertTrue(roots)
        self.assertTrue(all(case["covered_by_104"] for case in roots))
        self.assertTrue(all(case["width_drop"] > 0 for case in report["transfers"]))

    def test_two_zeros_and_two_units_cannot_end_with_head01(self):
        report = verify()
        self.assertEqual(report["variables"], 884)
        self.assertEqual(report["clauses"], 6607)
        self.assertEqual(report["checked_RUP_additions"], 3764)


if __name__ == "__main__":
    unittest.main()
