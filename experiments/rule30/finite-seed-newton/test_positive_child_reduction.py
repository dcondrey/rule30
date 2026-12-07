from __future__ import annotations

import json
from pathlib import Path
import unittest

from positive_child_reduction import audit


HERE = Path(__file__).resolve().parent


class PositiveChildReductionTests(unittest.TestCase):
    def test_counter_shift_and_barrier_switches(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "positive-child-reduction-verification.json").read_text()))
        self.assertEqual(len(report["arithmetic_cases"]), 20)
        self.assertEqual(sum(case["eligible"] for case in report["arithmetic_cases"]), 15)
        cases = {case["seed"]: case for case in report["cases"]}
        self.assertEqual(cases[4454]["first_admissible_barrier_break"], 2)
        self.assertEqual(cases[138]["first_admissible_barrier_break"], 2)
        self.assertEqual(cases[3814]["first_admissible_barrier_break"], 12)
        self.assertEqual(cases[19874]["first_positive_index"], 5)
        self.assertFalse(cases[19874]["algebraically_eligible"])
        self.assertEqual(cases[19874]["first_admissible_barrier_break"], 17)
        self.assertIsNone(cases[33674]["first_admissible_barrier_break"])
        self.assertEqual(cases[33674]["child"], 4454)
        self.assertEqual(cases[33674]["child_width"], 13)
        self.assertEqual(cases[33674]["checked_shifted_prefixes"][-1],
                         {"endpoint": 23, "shifted_endpoint": 22, "old_units": 4, "new_units": 3})
        self.assertIsNone(cases[130954]["first_admissible_barrier_break"])
        self.assertEqual(cases[130954]["child_width"], 14)
        self.assertEqual(cases[9626]["first_admissible_barrier_break"], 4)
        self.assertEqual(cases[1942037642]["first_admissible_barrier_break"], 2)


if __name__ == "__main__":
    unittest.main()
