"""Verify the post-capture equal-input rank obstruction and captured refill."""

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent
from zero_suffix import cap_states


class CapturedPairWidthFoldTests(unittest.TestCase):
    def test_equal_rank_inputs_and_independent_cube_minimum(self):
        report = json.loads((Path(__file__).resolve().parent /
                             "captured-pair-width-fold-verification.json").read_text())
        row, p = int(report["row"]), int(report["parent"])
        self.assertEqual((row, p), (71860482, 4751618))
        self.assertEqual(erase(row), p)
        self.assertEqual((normalize(row), normalize(p)), ((2, 4386), (2, 290)))
        original, parent = independent(row, 28), independent(p, 27)
        self.assertEqual(first_exit(parent), 25)
        self.assertGreaterEqual(parent[25][0], 0)
        self.assertIn(parent[25][1] & 16383, cap_states())
        self.assertEqual(first_exit(original), 28)
        signatures = [[original[i][0], parent[i][0],
                       original[i][1].bit_length() - parent[i][1].bit_length()]
                      for i in (25, 26, 27)]
        self.assertEqual(signatures, [[1, 0, -3], [2, 0, -10], [1, 0, -3]])
        self.assertEqual(signatures, report["signatures_25_26_27"])
        self.assertEqual([[original[i][1].bit_length(), parent[i][1].bit_length()]
                          for i in (25, 26, 27)], [[120, 123], [117, 127], [128, 131]])
        self.assertEqual([[d, str(v)] for d, v in parent[:26]], report["parent_frozen_actual_history"])
        found = []
        tested = 0
        sub = row
        while True:
            tested += 1
            q = erase(sub)
            if sub & 3 == 2 and q & 3 == 2:
                own, deleted = independent(sub, 27), independent(q, 27)
                c = first_exit(deleted)
                if (first_exit(own) is None and c is not None and c <= 25
                        and deleted[c][0] >= 0 and deleted[c][1] & 16383 in cap_states()
                        and own[26][0] - own[25][0] == 1 and own[27][0] - own[26][0] == -1
                        and all(own[i][1] and deleted[i][1] for i in (25, 26, 27))):
                    before = (own[25][0], deleted[25][0],
                              own[25][1].bit_length() - deleted[25][1].bit_length())
                    after = (own[27][0], deleted[27][0],
                             own[27][1].bit_length() - deleted[27][1].bit_length())
                    if before == after:
                        found.append(sub)
            if sub == 0:
                break
            sub = (sub - 1) & row
        self.assertEqual(tested, 64)
        self.assertEqual(found, [row])
        self.assertEqual([str(w) for w in found], report["realizing_submasks"])

    def test_refund_increment_and_one_step_capture_in_higher_lift(self):
        for r in (2, 3):
            row, p = assemble(r, 4386), assemble(r, 290)
            original, parent = independent(row, 28), independent(p, 28)
            self.assertEqual(first_exit(original), 28)
            self.assertEqual(first_exit(parent), 25)
            self.assertTrue(all(v & 16383 in cap_states() for _, v in parent[25:]))
            relative = [original[i][1].bit_length() - parent[i][1].bit_length()
                        for i in (25, 26, 27)]
            self.assertEqual(relative, [-3, -10, -3])
            self.assertEqual(relative[2] - relative[1], 7)
            self.assertEqual(original[27][0] - original[26][0], -1)
            self.assertEqual(parent[27][0] - parent[26][0], 0)
            self.assertEqual((original[25][0], original[26][0], original[27][0]),
                             (r - 1, r, r - 1))
            self.assertIn(original[28][1] & 16383, cap_states())


if __name__ == "__main__":
    unittest.main()
