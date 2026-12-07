from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from debt_one_kernel import HERE, noncrossing_cycle_offsets, verify_shared_tail
from defect_rank import core_step, normalize
from relay_debt import debt_orbit
from relay_noncrossing import compile_program
from verify import numbered_rows
from zero_change_kernel import COMPONENTS, ZERO_CHANGE_BOUND
from zero_suffix import DRIVE, cap_prefix_width


class DebtOneKernelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = TemporaryDirectory(prefix="rule30-restoration-cycle-test-")
        cls.addClassCleanup(cls.directory.cleanup)
        cls.checker = Path(cls.directory.name) / "checker"
        compile_program("check_restoration_cycle.c", cls.checker)
        cls.fixtures = json.loads((HERE / "debt-one-kernel-computation.json").read_text())["mixed_cycle_25"]

    def test_local_eighteen_bit_rank_has_a_closed_restoration_cycle(self) -> None:
        projected = []
        increments = []
        for i, fixture in enumerate(self.fixtures):
            seed, successor = fixture["seed"], fixture["successor"]
            actual = tuple(numbered_rows(seed, 4, DRIVE))[-1]
            self.assertEqual(sum(bit << p for p, bit in enumerate(actual)), successor)
            before_debt, before_core = normalize(seed)
            after_debt, after_core = normalize(successor)
            self.assertEqual(before_debt, fixture["debt"])
            self.assertEqual(after_debt, fixture["next_debt"])
            self.assertIn(before_debt, (0, 1))
            self.assertIn(after_debt, (0, 1))
            self.assertEqual(core_step(before_core), (after_debt - before_debt, after_core))
            self.assertIsNone(cap_prefix_width(seed))
            self.assertIsNone(cap_prefix_width(successor))
            target = self.fixtures[(i + 1) % len(self.fixtures)]["seed"]
            target_debt, target_core = normalize(target)
            self.assertEqual((after_debt, after_core & ((1 << 18) - 1)),
                             (target_debt, target_core & ((1 << 18) - 1)))
            projected.append((before_debt, before_core & ((1 << 18) - 1)))
            increments.append(after_debt - before_debt)
        self.assertEqual(sum(increments), 0)
        self.assertEqual(increments.count(1), 1)
        self.assertEqual(increments.count(-1), 1)
        self.assertEqual(len(projected), 17)

    def test_shared_tail_cannot_realize_the_first_nine_transitions(self) -> None:
        checked = verify_shared_tail(self.checker, self.fixtures)
        self.assertEqual(checked["counts"][8:], [19033088, 0])

    def test_noncrossing_domain_contains_the_same_restoration_cycle(self) -> None:
        checked = noncrossing_cycle_offsets(self.fixtures)
        self.assertEqual(checked, [{"offset": offset, "missing_indices": []}
                                   for offset in range(4)])

    def test_realizability_flag_does_not_descend_at_two_relay_creation(self) -> None:
        seed = 74890
        observed = tuple(
            sum(bit << position for position, bit in enumerate(row))
            for time, row in enumerate(numbered_rows(seed, 4, DRIVE))
            if time % 4 == 0
        )
        self.assertEqual(observed, (74890, 1245442))
        self.assertEqual(tuple(normalize(row) for row in observed), ((0, 74890), (2, 76)))
        self.assertEqual(core_step(seed), (2, 76))
        self.assertTrue(all(cap_prefix_width(row) is None for row in observed))
        self.assertLess(seed, 1 << 18)
        self.assertLess(seed, 1 << 36)
        self.assertEqual(max(18, 18 + 7 * 2 + 4), 36)

    def test_minimum_unit_excursion_bypasses_the_zero_change_kernel(self) -> None:
        kernel = set(COMPONENTS[1])
        mask = (1 << 18) - 1
        for seed in range(2, 139, 4):
            if seed & 127 == 2:
                continue
            rows = tuple(
                sum(bit << position for position, bit in enumerate(row))
                for time, row in enumerate(numbered_rows(seed, 8, DRIVE))
                if time % 4 == 0
            )
            states = tuple(normalize(row) for row in rows)
            bypass = (
                tuple(debt for debt, core in states) == (0, 1, 0)
                and all(row & 3 == 2 for row in rows)
                and all(cap_prefix_width(core) is None and core & mask not in kernel
                        for debt, core in states)
            )
            self.assertEqual(bypass, seed == 138, seed)
        self.assertEqual(rows, (138, 2050, 35234))
        self.assertEqual(states, ((0, 138), (1, 16), (0, 35234)))
        self.assertEqual(debt_orbit(138, 2), states)
        self.assertEqual(core_step(138), (1, 16))
        self.assertEqual(core_step(16), (-1, 35234))
        before = ZERO_CHANGE_BOUND
        after = (ZERO_CHANGE_BOUND + 1) + ZERO_CHANGE_BOUND
        self.assertEqual(after - before, 65051)

    def test_bypass_refill_has_a_twenty_six_cell_capture_cone(self) -> None:
        expected = ((0, 138), (1, 16), (0, 2466), (0, 14858))
        cone = max(14 + 7 * debt + 4 * block
                   for block, (debt, prefix) in enumerate(expected))
        self.assertEqual(cone, 26)
        for seed in (138, 138 + (1 << 26), 138 + (1 << 27), 138 + (1 << 86)):
            rows = tuple(
                sum(bit << position for position, bit in enumerate(row))
                for time, row in enumerate(numbered_rows(seed, 12, DRIVE))
                if time % 4 == 0
            )
            states = tuple(normalize(row) for row in rows)
            self.assertEqual(tuple((debt, core & 16383) for debt, core in states), expected)
            self.assertTrue(all(row & 3 == 2 for row in rows))
            self.assertEqual(tuple(cap_prefix_width(row) for row in rows),
                             (None, None, None, 14))
            self.assertEqual(debt_orbit(seed, 3), states)
        self.assertEqual(debt_orbit(138, 3)[-1], (0, 539146))

    def test_least_two_unit_restorations_reach_debt_two(self) -> None:
        for seed in range(2, 15755, 4):
            if seed & 127 == 2:
                continue
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for time, row in enumerate(numbered_rows(seed, 8, DRIVE))
                         if time % 4 == 0)
            states = tuple(normalize(row) for row in rows)
            stacked = (tuple(d for d, v in states) == (0, 1, 2)
                       and all(cap_prefix_width(v) is None for d, v in states))
            self.assertEqual(stacked, seed == 15754, seed)
        self.assertEqual(states, ((0, 15754), (1, 2022), (2, 244)))

    def test_two_unit_refills_return_and_capture_with_a_fixed_cone(self) -> None:
        base = debt_orbit(15754, 12)
        self.assertEqual(tuple(d for d, v in base), (0, 1, 2, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0))
        self.assertEqual(base[-1], (0, 4457168316368038410))
        cone = max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base))
        self.assertEqual(cone, 66)
        for seed in (15754, 15754 + (1 << 66), 15754 + (1 << 126)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for time, row in enumerate(numbered_rows(seed, 48, DRIVE))
                         if time % 4 == 0)
            states = tuple(normalize(row) for row in rows)
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in states),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in base))
            self.assertEqual(states, debt_orbit(seed, 12))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in states[:12]))
            self.assertEqual(cap_prefix_width(states[-1][1]), 14)
            self.assertEqual(states[-1][1] & 16383, 10762)


if __name__ == "__main__":
    unittest.main()
