from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from defect_rank import core_step, normalize
from relay_noncrossing import compile_program
from survivors import macro
from verify import numbered_rows
from zero_change_kernel import TAIL_DRIVE, TAIL_RESIDUES, ZERO_CHANGE_BOUND, verify
from zero_suffix import DRIVE, cap_prefix_width


class ZeroChangeKernelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = TemporaryDirectory(prefix="rule30-zero-change-kernel-test-")
        cls.addClassCleanup(cls.directory.cleanup)
        cls.checker = Path(cls.directory.name) / "checker"
        compile_program("check_zero_change_kernel.c", cls.checker)

    def test_complete_kernel_and_guarded_tail_dag_with_independent_gates(self) -> None:
        checked = verify(self.checker)
        self.assertEqual(checked["zero_change_transition_bound"], ZERO_CHANGE_BOUND)
        self.assertEqual(ZERO_CHANGE_BOUND, 65050)
        self.assertEqual(checked["tail_vertices"], 768)
        self.assertEqual(checked["independent"]["tail_components"], 0)

    def test_all_three_tail_residues_use_the_exact_complete_row_interface(self) -> None:
        for tail in TAIL_RESIDUES:
            self.assertEqual(tail & 31, 16)
            initial = 10 | (tail << 11)
            blocks = tuple(
                sum(bit << position for position, bit in enumerate(row))
                for time, row in enumerate(numbered_rows(initial, 8, DRIVE))
                if time % 4 == 0
            )
            self.assertEqual(blocks[-1], 10 | (macro(tail, TAIL_DRIVE) << 11))
            for before, after in zip(blocks, blocks[1:]):
                self.assertEqual(core_step(before), (0, after))
            for row in blocks:
                self.assertEqual(normalize(row), (0, row))
                self.assertEqual(row & 3, 2)
                self.assertIsNone(cap_prefix_width(row))

    def test_twenty_six_bit_acyclicity_is_refuted_by_finite_edges(self) -> None:
        fixtures = (
            (316971170, 5321555978, 48535714, 19955722),
            (154173450, 2568788130, 19955722, 18651298),
            (152869026, 2597748746, 18651298, 47611914),
            (316047370, 5350135970, 47611914, 48535714),
        )
        for seed, expected, before, after in fixtures:
            row = tuple(numbered_rows(seed, 4, DRIVE))[-1]
            successor = sum(bit << position for position, bit in enumerate(row))
            self.assertEqual(successor, expected)
            self.assertEqual(core_step(seed), (0, successor))
            self.assertEqual(seed & ((1 << 26) - 1), before)
            self.assertEqual(successor & ((1 << 26) - 1), after)
            self.assertIsNone(cap_prefix_width(seed))
            self.assertIsNone(cap_prefix_width(successor))


if __name__ == "__main__":
    unittest.main()
