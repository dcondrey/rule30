from __future__ import annotations

import json
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent


class UnitDensityBoundTests(unittest.TestCase):
    def test_short_pre_double_runs_pay_the_reduced_bank(self):
        report = json.loads((HERE / "unit-free-rank-verification.json").read_text())
        B, H = report["B"], report["H"]
        coefficient = B * (2 * H + 2) + 4 * H
        constant = B * (2 * H + 1) + 4 * H
        self.assertEqual((coefficient, constant), (18214836, 18149785))
        for case in report["cases"]:
            previous = None
            for point in case["unit_bank"]:
                n, units = point["index"], point["units"]
                self.assertLessEqual(n + 1, 4 * point["doubles"]
                                     + B * (units + point["consumptions"] + 1))
                credit = B * case["sigma"] + coefficient * units + constant - 1 - n
                self.assertGreaterEqual(credit, 0)
                if previous is not None:
                    self.assertEqual(credit - previous[1], coefficient - 1 if units > previous[0] else -1)
                previous = (units, credit)


if __name__ == "__main__":
    unittest.main()
