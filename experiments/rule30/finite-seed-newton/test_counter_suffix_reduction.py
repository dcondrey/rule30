from __future__ import annotations

import json
from pathlib import Path
import unittest

from counter_suffix_reduction import audit


HERE = Path(__file__).resolve().parent


class CounterSuffixReductionTests(unittest.TestCase):
    def test_exact_cuts_and_rejected_zero_returns(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "counter-suffix-reduction-verification.json").read_text()))
        cases = {case["seed"]: case for case in report["cases"]}
        self.assertEqual(cases[4454]["accepted"], [])
        rejected = next(cut for cut in cases[4454]["rejected"]
                        if (cut["start"], cut["endpoint"]) == (2, 3))
        self.assertEqual(rejected["child_width"], 21)
        self.assertEqual(rejected["first_failed_condition"], "strict_width_descent")
        self.assertEqual(cases[19874]["accepted"], [])
        accepted = next(cut for cut in cases[33674]["accepted"]
                        if (cut["start"], cut["endpoint"]) == (1, 23))
        self.assertEqual((accepted["child"], accepted["child_width"],
                          accepted["spent_units"], accepted["child_allowance"]), (4454, 13, 1, 3))
        self.assertEqual((accepted["original_units"], accepted["child_units"]), (4, 3))


if __name__ == "__main__":
    unittest.main()
