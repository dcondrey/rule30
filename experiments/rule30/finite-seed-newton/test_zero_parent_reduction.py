from __future__ import annotations

import json
from pathlib import Path
import unittest

from small_double_prefills import audit as audit_prefills
from zero_parent_reduction import audit


HERE = Path(__file__).resolve().parent


class ZeroParentReductionTests(unittest.TestCase):
    def test_exact_zero_ancestry_and_complete_lift(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "zero-parent-reduction-verification.json").read_text()))
        cases = {case["seed"]: case for case in report["cases"]}
        self.assertEqual(cases[2434186]["zero_ancestor_chain"], [2434186, 163362, 9626])
        self.assertEqual(cases[563362]["zero_ancestor_chain"], [563362, 32778, 2210])
        self.assertEqual(cases[1121250]["zero_ancestor_chain"], [1121250])
        self.assertEqual(cases[1121250]["terminal_parent"], [519, -1])
        self.assertEqual(cases[1121250]["physical_G_root"], 4454)
        self.assertEqual(cases[33674]["zero_ancestor_chain"], [33674])
        self.assertEqual(cases[33674]["physical_G_root"], 2200)
        self.assertEqual(cases[1942037642]["zero_ancestor_chain"][-1], 123633186)
        self.assertEqual(cases[4454]["terminal_parent"], [33674, 1])
        self.assertEqual(cases[19874]["terminal_parent"], [9, -1])

    def test_all_exact_prefills_of_the_small_double_tails(self):
        report = audit_prefills()
        self.assertEqual(report, json.loads((HERE / "small-double-prefills-verification.json").read_text()))
        self.assertEqual([[point["core"] for point in case["chain"]] for case in report["cases"]],
                         [[9626, 80778], [26010, 211850]])
        for case in report["cases"]:
            self.assertEqual(case["ending"]["kind"], "parent_stop")
            self.assertIsNone(case["ending"]["parent"])
            self.assertEqual(case["ending"]["depth"], 2)
            self.assertEqual([point["output_layers"] for point in case["ending"]["inverse_cases"]],
                             list(range(4)))
            self.assertTrue(all(point["physical_predecessor"] is None or point["input_layers"] != 1
                                for point in case["ending"]["inverse_cases"]))
            self.assertEqual(case["chain"][-1]["first_X"], 12)


if __name__ == "__main__":
    unittest.main()
