"""Retain both finite counters to the captured-control repair clock."""

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


class CausalRepairClockTests(unittest.TestCase):
    def test_deadline_failure_including_nonempty_parent_and_signed_endpoint(self):
        report = json.loads((Path(__file__).resolve().parent /
                             "causal-repair-clock-verification.json").read_text())
        self.assertEqual(int(report["producer"]), 4130)
        self.assertEqual(int(report["row"]), 4098)
        cube = []
        sub = 4130
        while True:
            cube.append(sub)
            if sub == 0:
                break
            sub = (sub - 1) & 4130
        decisions = report["decisions_in_producer_cube"]
        self.assertEqual([int(d["row"]) for d in decisions], sorted(cube))
        self.assertEqual([int(d["row"]) for d in decisions if d["status"] == "counter"],
                         [4098, 4130])
        self.assertFalse(any(d["status"] == "unresolved" for d in decisions))
        for row, parent, sigma, c, position, exit_at in ((4098, 2, 1, 2, 5, 9),
                                                       (4130, 34, 0, 1, 12, 12)):
            self.assertEqual(erase(row), parent)
            self.assertEqual(parent & row, parent)
            self.assertEqual(row & 3, 2)
            self.assertEqual(parent & 3, 2)
            self.assertEqual(normalize(row)[0], sigma)
            self.assertEqual(normalize(parent)[0], sigma)
            self.assertEqual(normalize(row)[1], normalize(parent)[1] + (1 << position))
            deadline = c + (position + 3) // 4 + 2
            self.assertEqual(deadline, 6)
            control = independent(parent, c)
            states = independent(row, exit_at)
            self.assertEqual(first_exit(control), c)
            self.assertGreaterEqual(control[-1][0], 0)
            self.assertIn(control[-1][1] & 16383, cap_states())
            self.assertIsNone(first_exit(states[:deadline + 1]))
            self.assertEqual(first_exit(states), exit_at)
            self.assertEqual(states[-1][0], -1)
            self.assertTrue(all(states[j + 1][0] - states[j][0] != 2
                                for j in range(exit_at - 1)))
        original = independent(4130, 52)
        self.assertEqual(first_exit(original), 12)
        self.assertEqual(next(i for i, (_, v) in enumerate(original)
                              if v & 16383 in cap_states()), 52)
        self.assertTrue(all(not r["double_sources_after_parent_X"] for r in report["scope"]))
        shadow = report["physical_shadow_relays"]
        sigma, core = normalize(4098)
        seed = assemble(shadow + sigma, core)
        physical = list(numbered_rows(seed, 4 * 9, DRIVE))
        for i, cells in enumerate(physical[::4]):
            packed = sum(bit << j for j, bit in enumerate(cells))
            self.assertEqual(str(packed), report["physical_original_macro_rows"][i])
            count, current = normalize(packed)
            self.assertGreater(count, 0)
            self.assertEqual([count - shadow, str(current)], report["original_states"][i])
            self.assertEqual(len(cells), seed.bit_length() + 4 * i)


if __name__ == "__main__":
    unittest.main()
