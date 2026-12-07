from __future__ import annotations

import json
from pathlib import Path
import unittest

from low_return_reset import audit


HERE = Path(__file__).resolve().parent


class LowReturnResetTests(unittest.TestCase):
    def test_real_banks_do_not_pay_for_the_clock_reset(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "low-return-reset-verification.json").read_text()))
        self.assertEqual([d for d, _ in report["original"]["orbit"][:5]], [0, 1, 2, 2, 1])
        old, new = report["old_child"], report["returned_row"]
        self.assertEqual((old["sigma"], old["physical_width"], old["first_game_exit"], old["exit_kind"]),
                         (0, 14, 2, "negative"))
        self.assertEqual((new["sigma"], new["physical_width"], new["first_game_exit"], new["exit_kind"]),
                         (1, 36, 5, "X"))
        self.assertIsNone(old["first_bank_failure"])
        self.assertIsNone(new["first_bank_failure"])
        self.assertEqual((report["old_value_before_return"], report["new_value_at_return"],
                          report["reset_increment"]), (72793735, 182146969, 109353234))
        death = report["death_cylinder"]
        self.assertEqual((death["guard_cells"], death["first_X"], death["steps_after_return"]), (57, 9, 5))


if __name__ == "__main__":
    unittest.main()
