from __future__ import annotations

import json
from pathlib import Path
import unittest

from consumption_spacing import verify
from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_prefix_width


HERE = Path(__file__).resolve().parent


class ConsumptionSpacingTest(unittest.TestCase):
    def test_complete_cones_force_the_next_zero_step(self) -> None:
        report = verify()
        self.assertEqual(len(report["head_cones"]), 16)
        self.assertEqual(len(report["forced_zero_cones"]), 48)
        self.assertEqual(report, json.loads((HERE / "consumption-spacing-verification.json").read_text()))

    def test_three_zero_steps_are_refuted_with_the_initial_buffer_retained(self) -> None:
        saved = json.loads((HERE / "consumption-delay-counterexample.json").read_text())
        self.assertEqual((saved["raw_seed"], saved["sigma"], saved["initial_core"]), (8194, 1, 64))
        self.assertEqual(tuple(d for d, v in saved["absolute_orbit"][:5]), (1, 0, 0, 1, 0))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(saved["absolute_orbit"])), 70)
        for raw in (8194, 8194 + (1 << 70), 8194 + (1 << 130)):
            sigma, core = normalize(raw)
            self.assertEqual(sigma, 1)
            relative = debt_orbit(core, 14)
            expected = tuple((sigma + d, v) for d, v in relative)
            actual = tuple((m - 2, v)
                           for m, v in (normalize(sum(bit << j for j, bit in enumerate(row)))
                                        for time, row in enumerate(numbered_rows(assemble(sigma + 2, core), 56, DRIVE))
                                        if time % 4 == 0))
            self.assertEqual(actual, expected)
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in actual),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in saved["absolute_orbit"]))
            self.assertTrue(all(d >= 0 and cap_prefix_width(v) is None for d, v in actual[:14]))
            self.assertEqual(actual[-1][0], -1)

    def test_zero_change_refills_the_six_modulo_sixteen_flag(self) -> None:
        saved = json.loads((HERE / "phase-six-replenishment.json").read_text())
        base = debt_orbit(18, 3)
        self.assertEqual(base, ((0, 18), (0, 310), (0, 4719), (-1, 10056162)))
        self.assertEqual((18 & 15, 310 & 15), (2, 6))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), 26)
        for seed in (18, 18 + (1 << 26), 18 + (1 << 86)):
            actual = tuple((m - 2, v)
                           for m, v in (normalize(sum(bit << j for j, bit in enumerate(row)))
                                        for time, row in enumerate(numbered_rows(assemble(2, seed), 12, DRIVE))
                                        if time % 4 == 0))
            self.assertEqual(actual, debt_orbit(seed, 3))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in actual),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in saved["absolute_orbit"]))
            self.assertEqual(actual[-1][0], -1)


if __name__ == "__main__":
    unittest.main()
