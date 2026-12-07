from __future__ import annotations

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from double_zero_predecessors import verify
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


class DoubleZeroPredecessorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = verify()

    def test_complete_selector_reduction_and_minimum(self):
        self.assertEqual(self.report, json.loads(
            (HERE / "double-zero-predecessors-verification.json").read_text()))
        self.assertEqual(self.report["eligible_counts"], [20, 0, 0, 0, 8, 0])
        self.assertEqual(self.report["surviving_selectors"], [74890, 205962])
        witness = self.report["least_witness"]
        self.assertEqual(witness["seed"], 163362)
        self.assertEqual(witness["orbit"][:3], [[0, 163362], [0, 2434186], [2, 2508]])
        self.assertEqual((witness["exit_kind"], witness["first_exit"]), ("X", 10))

    def test_replenishment_cylinder_keeps_the_full_exterior(self):
        witness = self.report["least_witness"]
        self.assertEqual(witness["historical_cone_bits"], 58)
        for added_bit in (58, 118):
            seed = witness["seed"] | (1 << added_bit)
            orbit = debt_orbit(seed, 10)
            numbered = []
            for time, row in enumerate(numbered_rows(assemble(2, seed), 40, DRIVE)):
                if time % 4:
                    continue
                layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
                numbered.append((layers - 2, core))
            self.assertEqual(numbered, list(orbit))
            self.assertEqual([d for d, _ in orbit], [d for d, _ in witness["orbit"]])
            self.assertTrue(all(v & 16383 not in cap_states() for _, v in orbit[:-1]))
            self.assertIn(orbit[-1][1] & 16383, cap_states())


if __name__ == "__main__":
    unittest.main()
