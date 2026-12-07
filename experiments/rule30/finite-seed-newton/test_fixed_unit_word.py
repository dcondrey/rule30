from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

from fixed_unit_word import verify_exclusion
from defect_rank import assemble, normalize
from g_root_width import numbered_G_predecessor
from three_unit_witness import audit as audit_three_units
from unit_budget_15 import verify as verify_finite_budget


HERE = Path(__file__).resolve().parent


class FixedUnitWordTests(unittest.TestCase):
    def test_all_tail_exclusion_and_sharp_agreement_bound(self):
        certificate = json.loads((HERE / "fixed-unit-word-exclusion.json").read_text())
        report = verify_exclusion(certificate)
        self.assertEqual(report, json.loads((HERE / "fixed-unit-word-exclusion-verification.json").read_text()))
        self.assertEqual((report["maximum_body_agreement"], report["least_maximum_witness"]), (12, 562918))
        self.assertEqual(report["first_game_exit"], 9)
        broken = copy.deepcopy(certificate)
        broken["wall_roots"].pop()
        with self.assertRaises(AssertionError):
            verify_exclusion(broken)

    def test_registered_fifteen_cell_predicate_independent_decisions(self):
        self.assertEqual(verify_finite_budget(), json.loads((HERE / "initial-unit-budget-decision.json").read_text()))

    def test_minimum_three_unit_witness_and_its_absent_prefill(self):
        report = audit_three_units()
        self.assertEqual(report, json.loads((HERE / "three-unit-witness-verification.json").read_text()))
        self.assertEqual([d for d, _ in report["orbit"][:4]], [0, 1, 2, 3])
        self.assertEqual((report["exit_kind"], report["first_game_exit"]), ("X", 13))
        prehistory = json.loads((HERE / "130954-unit-prehistory.json").read_text())
        self.assertEqual(prehistory["backward_chain"], [130954])
        cases = prehistory["checks"][0]["candidates"]
        self.assertEqual([case["output_layers"] for case in cases], list(range(4)))
        for case in cases:
            before = numbered_G_predecessor(assemble(case["output_layers"], 130954))
            self.assertEqual(before, case["physical_predecessor"])
            if before is not None:
                self.assertNotEqual(normalize(before)[0], 1)


if __name__ == "__main__":
    unittest.main()
