"""Verify the complete initial-X shapes and one-step negative boundary."""

import json
from pathlib import Path
import unittest

from defect_rank import normalize
from initial_x_erasure import SHAPES, initial_x_shapes
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


class InitialXErasureTests(unittest.TestCase):
    def test_complete_initial_X_shapes_exit_without_a_double(self):
        report = json.loads((Path(__file__).resolve().parent /
                             "initial-x-erasure-verification.json").read_text())
        self.assertEqual(initial_x_shapes(), SHAPES)
        self.assertIsNone(report["counter"])
        self.assertEqual(report["uniform_first_X_bound"], 2)
        captures = {2722: 1, 3594: 2, 3746: 1, 5642: 2,
                    5794: 1, 8714: 2, 12810: 1}
        for core in SHAPES:
            erased = core ^ (1 << (core.bit_length() - 1))
            self.assertEqual(normalize(erased)[0], 0)
            self.assertIn(erased, cap_states())
            self.assertNotIn(core, cap_states())
            stop = captures[core]
            states = independent(core, stop)
            self.assertIn(states[stop][1] & 16383, cap_states())
            self.assertTrue(all(v & 16383 not in cap_states() for _, v in states[:stop]))
            self.assertTrue(all(states[j + 1][0] - states[j][0] != 2 for j in range(stop - 1)))
            self.assertEqual(first_exit(independent(erased, 0)), 0)

    def test_head01_local_cone_produces_a_relay(self):
        for head in (2, 6, 10, 14):
            row = 2 | (head << 7)
            physical = list(numbered_rows(row, 4, DRIVE))
            packed = sum(bit << j for j, bit in enumerate(physical[-1]))
            self.assertEqual(packed & 127, 2)
            self.assertGreaterEqual(normalize(packed)[0], 1)


if __name__ == "__main__":
    unittest.main()
