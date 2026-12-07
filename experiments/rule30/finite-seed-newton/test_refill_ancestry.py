from __future__ import annotations

import json
from pathlib import Path
import unittest

from defect_rank import core_step
from refill_ancestry import verify


HERE = Path(__file__).resolve().parent


class RefillAncestryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = verify()

    def test_complete_incoming_cones(self):
        self.assertEqual(self.report, json.loads(
            (HERE / "refill-ancestry-verification.json").read_text()))
        self.assertEqual(
            [[len(case["eligible_parent_cores"]) for case in report["incoming_cases"]]
             for report in self.report["cylinders"]],
            [[0, 0, 60, 0], [0, 0, 0, 181]])
        self.assertTrue(all(report["all_predecessors_positive"]
                            for report in self.report["cylinders"]))

    def test_full_exterior_extensions_preserve_incoming_increment(self):
        for report, expected in zip(self.report["cylinders"], (1, 2)):
            mask = (1 << report["modulus_bits"]) - 1
            case = next(c for c in report["incoming_cases"] if c["delta"] == expected)
            for parent in (min(case["eligible_parent_cores"]),
                           max(case["eligible_parent_cores"])):
                for added_bit in (case["input_width"] - 7,
                                  case["input_width"] + 53):
                    change, child = core_step(parent | (1 << added_bit))
                    self.assertEqual(change, expected)
                    self.assertEqual(child & mask, report["residue"])


if __name__ == "__main__":
    unittest.main()
