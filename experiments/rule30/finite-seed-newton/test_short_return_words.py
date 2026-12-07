from __future__ import annotations

import json
from pathlib import Path
import unittest

from short_gap_capture import audit_witness
from short_return_word import audit_switches, verify as verify_initial_word
from successive_gap_word import entry_bound_53
from unit_entry_bank import audit as audit_entry_bank
from width_entry_budget import HORIZON, INPUT_WIDTH, MAX_ENTRIES, ROW_WIDTH


HERE = Path(__file__).resolve().parent


class ShortReturnWordTests(unittest.TestCase):
    def test_independent_word_proofs_and_reduced_input_bound(self):
        self.assertEqual(verify_initial_word(), {"variables": 2145, "clauses": 16487,
                                                "checked_RUP_additions": 25682})
        bound = entry_bound_53()
        self.assertEqual(bound["successive_gap_word"], {"variables": 1711, "clauses": 13100,
                                                       "checked_RUP_additions": 18962})
        self.assertEqual((HORIZON, MAX_ENTRIES, INPUT_WIDTH, ROW_WIDTH), (53, 15, 59, 271))
        self.assertEqual(bound["maximum_counterexample_width_by_53"], INPUT_WIDTH)

    def test_precondition_and_prescribed_complete_histories(self):
        report = audit_switches()
        self.assertEqual(report, json.loads((HERE / "short-return-word-switches.json").read_text()))
        cases = {case["raw_seed"]: case for case in report["cases"]}
        self.assertEqual([d for d, _ in cases[14730]["orbit"][:6]], [0, 1, 0, 0, 1, 0])
        self.assertEqual(cases[14730]["first_exit"], 6)
        self.assertEqual(cases[1154]["sigma"], 1)
        self.assertEqual(cases[1154]["initial_core"], 9)

    def test_one_gap_three_remains_valid_without_immediate_capture(self):
        report = audit_witness()
        self.assertEqual(report, json.loads((HERE / "short-gap-capture-verification.json").read_text()))
        self.assertEqual((report["raw_seed"], report["sigma"], report["initial_core"]), (8194, 1, 64))
        self.assertEqual([d for d, _ in report["orbit"][:6]], [1, 0, 0, 1, 0, 0])
        self.assertEqual((report["exit_kind"], report["first_exit"]), ("negative", 14))

    def test_unit_funded_entry_bank_and_single_initial_double_credit(self):
        report = audit_entry_bank()
        self.assertEqual(report, json.loads((HERE / "unit-entry-bank-verification.json").read_text()))
        cases = {case["seed"]: case for case in report["cases"]}
        source = cases[1942037642]
        self.assertEqual(source["first_uncredited_failure"], 6)
        self.assertEqual((source["bank"][6]["units"], source["bank"][6]["entries"],
                          source["bank"][6]["initial_double"], source["bank"][6]["credit"]), (0, 1, 1, 0))
        self.assertEqual((cases[163362]["first_positive"], cases[163362]["first_positive_index"]), (2, 1))


if __name__ == "__main__":
    unittest.main()
