from __future__ import annotations

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from double_double import verify
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


class DoubleDoubleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = verify()

    def test_complete_minimum_adjacent_double_counterexample(self):
        self.assertEqual(self.report, json.loads(
            (HERE / "double-double-verification.json").read_text()))
        self.assertEqual([len(c["eligible_sources"]) for c in self.report["cases"]],
                         [0, 0, 0, 44, 0, 48])
        witness = self.report["least_witness"]
        self.assertEqual(witness["orbit"][:3], [[0, 943137930], [2, 983014], [4, 907]])
        self.assertEqual((witness["exit_kind"], witness["first_exit"]), ("X", 24))

    def test_full_finite_capture_cylinder(self):
        witness = self.report["least_witness"]
        self.assertEqual(witness["historical_cone_bits"], 128)
        for bit in (128, 188):
            seed = witness["seed"] | (1 << bit)
            orbit = debt_orbit(seed, 24)
            numbered = []
            for time, row in enumerate(numbered_rows(assemble(2, seed), 96, DRIVE)):
                if time % 4:
                    continue
                layers, core = normalize(sum(value << j for j, value in enumerate(row)))
                numbered.append((layers - 2, core))
            self.assertEqual(numbered, list(orbit))
            self.assertEqual([d for d, _ in orbit], [d for d, _ in witness["orbit"]])
            self.assertTrue(all(d >= 0 and core & 16383 not in cap_states()
                                for d, core in orbit[:-1]))
            self.assertIn(orbit[-1][1] & 16383, cap_states())


if __name__ == "__main__":
    unittest.main()
