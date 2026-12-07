"""Verify the complete first-X1 certificate and its finite exterior realization."""

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from first_x1_erasure import shapes
from highest_deletion_transfer import erase
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent
from zero_suffix import cap_states


class FirstX1ErasureTests(unittest.TestCase):
    def test_complete_preimages_and_all_retained_histories(self):
        report = json.loads((Path(__file__).resolve().parent /
                             "first-x1-erasure-verification.json").read_text())
        preimages, cores = shapes()
        self.assertEqual(preimages, report["preimages"])
        self.assertEqual(list(cores), report["cores"])
        self.assertEqual(len(cores), 102)
        self.assertEqual(report["uniform_first_X_bound"], 52)
        self.assertIsNone(report["counter"])
        for record in report["shape_records"]:
            core, stop = record["core"], record["capture"]
            self.assertEqual(core & 3, 2)
            self.assertEqual(normalize(core)[0], 0)
            control = independent(erase(core), 1)
            self.assertNotIn(control[0][1] & 16383, cap_states())
            self.assertIn(control[1][1] & 16383, cap_states())
            states = independent(core, stop)
            self.assertEqual([[d, str(v)] for d, v in states], record["states"])
            self.assertIn(states[stop][1] & 16383, cap_states())
            self.assertTrue(all(v & 16383 not in cap_states() for _, v in states[:stop]))
            self.assertTrue(all(states[j + 1][0] - states[j][0] != 2
                                for j in range(1, stop - 1)))

    def test_maximum_capture_survives_full_finite_exterior(self):
        base = assemble(53, 4130)
        extended = assemble(53, 4130 | (1 << 950))
        original = independent(base, 52)
        complete = independent(extended, 52)
        self.assertEqual([d for d, _ in original], [d for d, _ in complete])
        self.assertEqual(first_exit(original), 52)
        self.assertEqual(first_exit(complete), 52)
        self.assertTrue(all(d >= 0 for d, _ in complete))
        self.assertIn(complete[-1][1] & 16383, cap_states())


if __name__ == "__main__":
    unittest.main()
