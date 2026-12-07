"""Verify complete near prefixes and all-buffer constructor boundaries."""

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent
from zero_suffix import cap_states


class LiftedRetainedExtensionsTests(unittest.TestCase):
    def test_every_near_shape_has_its_complete_certified_prefix(self):
        report = json.loads((Path(__file__).resolve().parent /
                             "lifted-retained-extensions-verification.json").read_text())
        self.assertIsNone(report["counter"])
        expected = {4386: (28, 122, 117, 79), 130954: (13, 73, 60, 54)}
        for family in report["families"]:
            base = family["base"]
            self.assertEqual((family["base_first_X"], family["guard"], len(family["records"]),
                              family["uniform_first_X_bound"]), expected[base])
            self.assertEqual([record["added_position"] for record in family["records"]],
                             [s for s in range(2, family["guard"]) if not (base >> s & 1)])
            for record in family["records"]:
                core, c = int(record["core"]), record["first_X"]
                self.assertEqual(core, base | (1 << record["added_position"]))
                self.assertEqual(normalize(core)[0], 0)
                self.assertEqual(core & 3, 2)
                states = independent(core, c)
                self.assertEqual([[d, str(v)] for d, v in states], record["states"])
                self.assertIn(states[c][1] & 16383, cap_states())
                self.assertTrue(all(v & 16383 not in cap_states() for _, v in states[:c]))
                self.assertTrue(all(states[j + 1][0] - states[j][0] != 2
                                    for j in range(c - 1)))
                self.assertEqual(record["events"], [])

    def test_far_boundary_and_maximum_lifetimes_with_positive_buffer(self):
        for base, guard, c, maximizing, maximum in ((4386, 122, 28, 37, 79),
                                                   (130954, 73, 13, 2, 54)):
            r = c + 1
            original = independent(assemble(r, base | (1 << guard)), c)
            parent = independent(assemble(r, base), c)
            self.assertEqual([d for d, _ in original], [d for d, _ in parent])
            self.assertEqual([v & 16383 in cap_states() for _, v in original],
                             [v & 16383 in cap_states() for _, v in parent])
            self.assertEqual(first_exit(original), c)
            self.assertEqual(first_exit(parent), c)
            self.assertTrue(all(d > 0 for d, _ in original))
            longest = independent(assemble(maximum + 1, base | (1 << maximizing)), maximum)
            self.assertEqual(first_exit(longest), maximum)
            self.assertTrue(all(d > 0 for d, _ in longest))
            self.assertIn(longest[-1][1] & 16383, cap_states())


if __name__ == "__main__":
    unittest.main()
