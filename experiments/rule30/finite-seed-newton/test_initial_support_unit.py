from __future__ import annotations

import json
from pathlib import Path
import unittest

from initial_support_unit import audit


HERE = Path(__file__).resolve().parent


class InitialSupportUnitTests(unittest.TestCase):
    def test_registered_falsifier_retains_actual_relay_debts(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "initial-support-unit-verification.json").read_text()))
        self.assertEqual(report["head01_inputs"], 1127)
        self.assertEqual(report["violations"], [])
        named = {case["raw_row"]: case for case in report["cases"]
                 if case["numbered_complete_replay"]}
        self.assertEqual(len(named), 29)
        self.assertEqual((named[130]["sigma"], named[130]["normalized_core"]), (1, 1))
        self.assertEqual(named[1154]["repeated_intervals_at_6_and_21"],
                         [[0, 1], [0, 1]])
        self.assertEqual(named[18907394]["repeated_intervals_at_6_and_21"],
                         [[2, 3], [2, 3]])
        self.assertEqual(named[3814]["first_game_exit"], 17)


if __name__ == "__main__":
    unittest.main()
