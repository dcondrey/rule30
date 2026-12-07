from __future__ import annotations

import json
from pathlib import Path
import unittest

from entry_budget_15 import audit


HERE = Path(__file__).resolve().parent


class EntryBudget15Tests(unittest.TestCase):
    def test_complete_initial_double_classification_and_entry_sign(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "entry-budget-15-verification.json").read_text()))
        self.assertEqual([case["seed"] for case in report["cases"]], [9626, 26010])
        self.assertIsNone(report["least_entry_counterexample"])
        self.assertEqual(report["least_uncredited_bank_counterexample"], 9626)
        for case in report["cases"]:
            self.assertEqual(case["first_double_index"], 2)
            self.assertEqual(case["first_uncredited_failure"], 8)
            self.assertEqual(case["first_game_exit"], 11)
            self.assertEqual(case["historical_guard_cells"], 58)
            self.assertEqual((case["bank"][8]["units"], case["bank"][8]["entries"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
