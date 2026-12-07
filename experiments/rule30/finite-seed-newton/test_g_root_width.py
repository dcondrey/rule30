from __future__ import annotations

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from g_root_width import measure, numbered_G_predecessor, numbered_predecessor, verify
from relay_debt import debt_orbit
from root_debt_burial import audit


HERE = Path(__file__).resolve().parent


class FiniteGRootTests(unittest.TestCase):
    def test_normalization_refill_and_complete_capture(self):
        report = verify()
        self.assertEqual(report, json.loads((HERE / "g-root-width-counterexample.json").read_text()))
        case = next(case for case in report["cases"] if case["seed"] == 138)
        self.assertEqual(case["first_violation"]["potential_increment"], 1)
        self.assertEqual([frame[0] for frame in case["orbit"]], [0, 1, 0, 0])
        self.assertEqual(report["affine_zero_increment"], [4, -1])
        self.assertEqual(report["affine_unit_increment"], [-3, 1])
        repeated = next(case for case in report["cases"] if case["seed"] == 4454)
        self.assertEqual([(repeated["measurements"][n]["eta"], repeated["measurements"][n]["age"],
                           repeated["orbit"][n][0]) for n in (20, 21)], [(93, 20, 0), (90, 0, 1)])

    def test_exact_33674_has_no_normalized_T_predecessor(self):
        report = json.loads((HERE / "33674-predecessor-exclusion.json").read_text())
        self.assertEqual([case["output_layers"] for case in report["cases"]], list(range(4)))
        for case in report["cases"]:
            row = assemble(case["output_layers"], report["target_core"])
            for step in case["reverse_steps"]:
                self.assertEqual(row, step["output"])
                before = numbered_predecessor(row, (0, 0, 1, 1)[step["forward_phase"]])
                self.assertEqual(before, step["input"])
                if before is None:
                    break
                row = before
            else:
                self.assertNotEqual(normalize(row)[0], 1)
        self.assertEqual(numbered_G_predecessor(33674), 2200)

    def test_complete_root_and_debt_return_across_units(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "root-debt-burial.json").read_text()))
        cases = {case["raw_seed"]: case for case in report["cases"]}
        self.assertEqual(cases[1154]["sigma"], 1)
        self.assertEqual(cases[1154]["initial_core"], 9)
        self.assertEqual([entry["indices"] for entry in cases[4454]["returns"]], [[0, 2], [2, 17]])
        self.assertEqual([entry["unit_transitions"] for entry in cases[4454]["returns"]], [[0], [5]])

    def test_initial_root_unit_allowance_fails_before_capture(self):
        report = json.loads((HERE / "initial-root-unit-budget-counterexample.json").read_text())
        for case in report["cases"]:
            self.assertEqual(measure(case["raw_seed"]), case["initial_measure"])
            orbit = [(case["sigma"] + d, core)
                     for d, core in debt_orbit(case["initial_core"], case["exit_index"])]
            units = 0
            for state, (debt, core) in zip(case["states"], orbit):
                n = state["index"]
                if n and debt - orbit[n - 1][0] == 1:
                    units += 1
                self.assertEqual((state["debt"], state["core"], state["units"]), (debt, core, units))
                self.assertEqual(state["root_unit_bank"], case["initial_root_allowance"] - units)
        witness = report["cases"][0]
        self.assertEqual((witness["raw_seed"], witness["first_bank_failure"]), (33674, 22))
        self.assertEqual(witness["states"][22]["initial_width_unit_bank"], 0)


if __name__ == "__main__":
    unittest.main()
