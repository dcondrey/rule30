from __future__ import annotations

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from relay_debt import core_predecessor, debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_prefix_width


HERE = Path(__file__).resolve().parent


class Residue26ReplenishmentTest(unittest.TestCase):
    def test_initial_residue_twenty_six_has_a_positive_first_exit(self) -> None:
        saved = json.loads((HERE / "residue26-positive-exit-witness.json").read_text())
        self.assertEqual(saved["seed"], 922)
        base = debt_orbit(922, 14)
        self.assertEqual(base, tuple(tuple(state) for state in saved["orbit_to_exit"]))
        self.assertEqual(base[:4], ((0, 922), (0, 14882), (0, 233610), (1, 30200)))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), 70)
        for seed in (922, 922 + (1 << 70), 922 + (1 << 130)):
            actual = tuple((m - 2, v)
                           for m, v in (normalize(sum(bit << j for j, bit in enumerate(row)))
                                        for time, row in enumerate(numbered_rows(assemble(2, seed), 56, DRIVE))
                                        if time % 4 == 0))
            self.assertEqual(actual, debt_orbit(seed, 14))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in actual),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in base))
            self.assertTrue(all(d >= 0 for d, v in actual[:14]))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in actual))
            self.assertEqual(actual[-1][0], -1)
        self.assertIsNone(core_predecessor(922))

    def test_minimum_in_residue_class_for_eight_block_positive_exit(self) -> None:
        for exterior in range(29):
            seed = 26 + (exterior << 5)
            positive = False
            for time, row in enumerate(numbered_rows(assemble(2, seed), 32, DRIVE)):
                if time % 4:
                    continue
                m, v = normalize(sum(bit << j for j, bit in enumerate(row)))
                if cap_prefix_width(v) is not None or m < 2:
                    break
                if m > 2:
                    positive = True
                    break
            self.assertEqual(positive, seed == 922, seed)

    def test_positive_parent_does_not_protect_the_restored_residue(self) -> None:
        saved = json.loads((HERE / "restored26-positive-exit-witness.json").read_text())
        base = debt_orbit(18918, 8)
        self.assertEqual(base, tuple(tuple(state) for state in saved["orbit_to_exit"]))
        self.assertEqual(tuple(d for d, v in base), (0, 1, 1, 1, 1, 1, 2, 1, 1))
        self.assertEqual(base[1], (1, 2458))
        self.assertEqual(base[1][1] & 31, 26)
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), 57)
        for seed in (18918, 18918 + (1 << 57), 18918 + (1 << 117)):
            actual = tuple((m - 2, v)
                           for m, v in (normalize(sum(bit << j for j, bit in enumerate(row)))
                                        for time, row in enumerate(numbered_rows(assemble(2, seed), 32, DRIVE))
                                        if time % 4 == 0))
            self.assertEqual(actual, debt_orbit(seed, 8))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in actual),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in base))
            self.assertTrue(all(d >= 0 and cap_prefix_width(v) is None for d, v in actual[:8]))
            self.assertEqual(actual[-1][1] & 16383, 4618)
            self.assertEqual(cap_prefix_width(actual[-1][1]), 14)
        self.assertEqual(core_predecessor(18918), (20391050, 2))

    def test_minimum_for_the_registered_two_unit_restorations(self) -> None:
        for seed in range(6, 18919, 4):
            if seed & 127 == 2:
                continue
            positive = False
            for time, row in enumerate(numbered_rows(assemble(2, seed), 32, DRIVE)):
                if time % 4:
                    continue
                block = time // 4
                m, v = normalize(sum(bit << j for j, bit in enumerate(row)))
                d = m - 2
                if cap_prefix_width(v) is not None:
                    break
                if block == 0:
                    continue
                if block == 1:
                    if d != 1 or v & 31 != 26:
                        break
                elif d != 1:
                    positive = d == 2
                    break
            self.assertEqual(positive, seed == 18918, seed)


if __name__ == "__main__":
    unittest.main()
