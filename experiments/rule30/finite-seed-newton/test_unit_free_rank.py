from __future__ import annotations

import json
from pathlib import Path
import unittest

from unit_free_rank import audit


HERE = Path(__file__).resolve().parent


class UnitFreeRankTests(unittest.TestCase):
    def test_complete_named_histories_and_phase_changes(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "unit-free-rank-verification.json").read_text()))
        self.assertEqual((report["B"], report["H"], report["unit_wait_addend"]),
                         (65051, 139, 418))
        self.assertEqual(report["unit_bank_refill"], 27256368)
        cases = {case["raw_seed"]: case for case in report["cases"]}
        adjacent = cases[943137930]["intervals"][0]["states"]
        self.assertEqual([s["debt"] for s in adjacent[:4]], [0, 2, 4, 3])
        self.assertTrue(all(adjacent[j + 1]["rank"] < adjacent[j]["rank"] for j in range(3)))
        delayed = cases[262118]["intervals"][0]["states"]
        self.assertEqual([s["debt"] for s in delayed[:3]], [0, 2, 2])
        self.assertFalse(delayed[2]["negative_seen"])
        self.assertTrue(delayed[3]["negative_seen"])
        self.assertEqual(cases[1154]["sigma"], 1)
        self.assertEqual(cases[1154]["initial_core"], 9)
        self.assertEqual([frame["exit"]["kind"] for frame in cases[4454]["intervals"]],
                         ["unit", "unit", "unit", "X"])


if __name__ == "__main__":
    unittest.main()
