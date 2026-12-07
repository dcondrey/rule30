from __future__ import annotations

import json
from pathlib import Path
import unittest

from quiet_aged_double import audit
from relay_debt import debt_orbit


HERE = Path(__file__).resolve().parent


class QuietAgedDoubleTests(unittest.TestCase):
    def test_three_quiet_zeros_are_excluded_and_two_are_sharp(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "quiet-aged-double-verification.json").read_text()))
        self.assertEqual(report["physical_parent_count"], 7808)
        self.assertEqual(report["physical_head01_count"], 0)
        self.assertEqual(report["normalized_initial_01"], [])
        self.assertEqual(report["realizing_prefixes"], [])
        self.assertIsNone(report["witness"])
        self.assertEqual(debt_orbit(9626, 3),
                         ((0, 9626), (0, 163362), (0, 2434186), (2, 2508)))


if __name__ == "__main__":
    unittest.main()
