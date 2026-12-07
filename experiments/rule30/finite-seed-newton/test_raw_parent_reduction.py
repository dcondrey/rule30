from __future__ import annotations

import json
from pathlib import Path
import unittest

from raw_parent_reduction import audit
from raw_unit_budget import audit as audit_budget


HERE = Path(__file__).resolve().parent


class RawParentReductionTests(unittest.TestCase):
    def test_raw_budget_switches_retain_sigma(self):
        report = audit_budget()
        self.assertEqual(report, json.loads((HERE / "raw-unit-budget-verification.json").read_text()))
        cases = {case["raw_seed"]: case for case in report["cases"]}
        self.assertEqual((cases[2]["sigma"], cases[2]["core"], cases[2]["physical_width"]), (1, 0, 2))
        self.assertEqual((cases[1154]["sigma"], cases[1154]["core"]), (1, 9))
        states = cases[1154]["orbit"]
        self.assertEqual([k for k in range(len(states) - 1)
                          if states[k + 1][0] - states[k][0] == 1], [6, 21])
        self.assertEqual(cases[1154]["first_game_exit"], 29)
        self.assertEqual((cases[3714]["sigma"], cases[3714]["core"],
                          cases[3714]["first_game_exit"]), (1, 29, 4))

    def test_exact_quiet_parent_identity_and_root_family(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "raw-parent-reduction-verification.json").read_text()))
        relations = {(case["core"], case["sigma"]): case for case in report["parent_relations"]}
        self.assertIsNone(relations[(38316, 1)]["quiet_parent"])
        self.assertEqual(relations[(38316, 2)]["quiet_parent"], 41680870)
        self.assertEqual(relations[(19874, 0)]["quiet_parent"], 1154)
        self.assertIsNone(relations[(4454, 0)]["quiet_parent"])
        self.assertEqual(relations[(4454, 1)]["quiet_parent"], 33674)
        lifts = {case["raw_row"]: case for case in report["lifts"]}
        self.assertEqual(lifts[1121250]["quiet_ancestor_chain"], [1121250, 66434, 4454])
        self.assertEqual(lifts[19874]["quiet_ancestor_chain"], [19874, 1154])
        self.assertEqual(lifts[66434]["lift"]["prepended_unit"], 1)
        self.assertEqual(lifts[19874]["lift"]["prepended_unit"], 0)
        critical = lifts[1154]["critical_buffer"]
        self.assertEqual((critical["initial_sigma"], critical["least_buffer"],
                          critical["first_actual_zero"]), (1, 1, 1))
        self.assertTrue(critical["ends_at_unit"])
        self.assertLess(critical["first_actual_zero"], critical["endpoint"])
        self.assertTrue(all(not case["critical_buffer"]["ends_at_unit"] or
                            case["critical_buffer"]["first_actual_zero"] <
                            case["critical_buffer"]["endpoint"] for case in lifts.values()))
        roots = report["root_family"]
        self.assertEqual([case["sigma"] for case in roots], [0, 1, 2, 3, 4, 8])
        self.assertTrue(all(case["quiet_parent"] is None and case["first_X"] == 24 for case in roots))
        self.assertEqual([case["physical_parent"] for case in roots[:2]], [2200, 281617])


if __name__ == "__main__":
    unittest.main()
