from __future__ import annotations

import json
from pathlib import Path
import unittest

from incoming_spacing import numbered_orbit, verify
from relay_debt import debt_orbit
from zero_suffix import cap_states


HERE = Path(__file__).resolve().parent


class IncomingSpacingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = verify()

    def test_minimum_admissible_three_gap(self):
        self.assertEqual(self.report, json.loads(
            (HERE / "incoming-spacing-counterexample.json").read_text()))
        self.assertEqual(self.report["zero_entries"], [2, 5])
        self.assertEqual(self.report["independently_checked_smaller_seeds"], 3566)
        self.assertEqual((self.report["exit_kind"], self.report["first_exit"]), ("X", 6))
        self.assertEqual(self.report["raw_checker"], {"kind": "cap", "block": 6})

    def test_both_finite_exit_cylinders_preserve_the_growing_exterior(self):
        for seed, cone, end, kind in ((14730, 42, 6, "X"), (285066, 118, 26, "negative")):
            reference = debt_orbit(seed, end)
            for added_bit in (cone, cone + 60):
                extended = seed | (1 << added_bit)
                orbit = debt_orbit(extended, end)
                self.assertEqual(numbered_orbit(extended, end), list(orbit))
                self.assertEqual([d for d, _ in orbit], [d for d, _ in reference])
                self.assertTrue(all(d >= 0 and v & 16383 not in cap_states()
                                    for d, v in orbit[:-1]))
                if kind == "X":
                    self.assertIn(orbit[-1][1] & 16383, cap_states())
                else:
                    self.assertEqual(orbit[-1][0], -1)


if __name__ == "__main__":
    unittest.main()
