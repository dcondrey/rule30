"""Verify the complete retained-control extension certificate and its boundaries."""

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent
from zero_suffix import cap_states


class NegativeParentExtensionFamilyTests(unittest.TestCase):
    def test_complete_near_shapes_and_repeated_core9_interval(self):
        report = json.loads((Path(__file__).resolve().parent /
                             "negative-parent-extension-family-verification.json").read_text())
        self.assertEqual((report["base_capture"], report["base_guard"]), (47, 177))
        self.assertEqual(report["uniform_first_X_bound"], 83)
        self.assertIsNone(report["counter"])
        self.assertEqual([r["core"] for r in report["records"]],
                         [1 | (1 << l) for l in range(1, 177)])
        for record in report["records"]:
            core, capture = record["core"], record["capture"]
            self.assertEqual(normalize(core)[0], 0)
            states = independent(core, capture)
            self.assertEqual([[d, str(v)] for d, v in states], record["states"])
            self.assertIn(states[capture][1] & 16383, cap_states())
            self.assertTrue(all(v & 16383 not in cap_states() for _, v in states[:capture]))
            self.assertTrue(all(states[j + 1][0] - states[j][0] != 2 for j in range(capture - 1)))
            for event in record["events"]:
                self.assertFalse(event["violates"])
                if event["kind"] == "pair":
                    row = int(event["row"])
                    p = int(event["proper"]["proper_survivor"])
                    self.assertEqual(p & row, p)
                    self.assertNotEqual(p, row)
                    self.assertEqual(normalize(p)[0], event["proper"]["proper_sigma"])
                    self.assertIsNone(first_exit(independent(p, event["source"])))
        nine = next(r for r in report["records"] if r["core"] == 9)
        self.assertEqual(nine["unit_sources"], [6, 21])
        self.assertEqual(nine["unit_source_heights"], [-1, -1])
        self.assertEqual(first_exit(independent(1154, 34)), 29)

    def test_guard_boundary_and_maximum_capture_keep_actual_exit(self):
        control = independent(130, 47)
        extended_row = assemble(1, 1 | (1 << 177))
        extended = independent(extended_row, 47)
        self.assertEqual(erase(extended_row), 130)
        self.assertEqual([d for d, _ in control], [d for d, _ in extended])
        self.assertEqual([v & 16383 in cap_states() for _, v in control],
                         [v & 16383 in cap_states() for _, v in extended])
        self.assertEqual(first_exit(control), 17)
        self.assertEqual(first_exit(extended), 17)
        self.assertEqual(extended[21][0], 0)
        maximum = independent(assemble(84, 1 | (1 << 48)), 83)
        self.assertEqual(first_exit(maximum), 83)
        self.assertTrue(all(d > 0 for d, _ in maximum))
        self.assertIn(maximum[-1][1] & 16383, cap_states())


if __name__ == "__main__":
    unittest.main()
