"""Retain the finite counter to the proposed induction transfer."""

import json
from pathlib import Path
import unittest

from defect_rank import normalize
from highest_deletion_transfer import erase, failure
from post_control_exit_budget import first_exit
from raw_parent_reduction import raw_orbit
from survivors import macro
from unit_deletion_signature import independent
from verify import numbered_rows
from zero_suffix import DRIVE


class HighestDeletionTransferTests(unittest.TestCase):
    def test_empty_body_is_outside_relay_erasure_bound(self):
        original = independent(2, 2)
        erased = independent(0, 1)
        self.assertEqual(normalize(2), (1, 0))
        self.assertEqual(first_exit(original), 2)
        self.assertEqual(first_exit(erased), 1)
        self.assertEqual(original[1][0], 0)
        self.assertEqual(erased[1][0], -1)
        self.assertGreater(normalize(2)[0], first_exit(erased) - 1)

    def test_quiet_control_transfer_fails_with_equal_initial_debt(self):
        report = json.loads((Path(__file__).resolve().parent /
                             "highest-deletion-transfer-verification.json").read_text())
        row, endpoint = int(report["row"]), report["endpoint"]
        self.assertEqual((row, endpoint), (3814, 14))
        initial_control = erase(row)
        physical = list(numbered_rows(row, 4 * endpoint, DRIVE))
        successor = sum(bit << j for j, bit in enumerate(physical[4]))
        inherited = macro(initial_control)
        refreshed = erase(successor)
        self.assertEqual((initial_control, successor, inherited, refreshed),
                         (1766, 58114, 28418, 25346))
        self.assertEqual(refreshed & inherited, refreshed)
        self.assertNotEqual(refreshed, inherited)
        self.assertEqual(normalize(inherited)[0], 1)
        self.assertEqual(normalize(refreshed)[0], 1)
        self.assertIsNone(first_exit(independent(row, endpoint)))
        self.assertIsNone(first_exit(independent(initial_control, 1)))
        self.assertIsNone(first_exit(independent(refreshed, endpoint - 1)))
        self.assertEqual(first_exit(independent(initial_control, endpoint)), endpoint)
        self.assertEqual(independent(initial_control, endpoint)[-1][0], -1)
        self.assertEqual(first_exit(independent(row, 17)), 17)
        for time, cells in enumerate(physical[::4]):
            packed = sum(bit << j for j, bit in enumerate(cells))
            sigma, core = normalize(packed)
            self.assertEqual((sigma, core), raw_orbit(row, endpoint)[time])
        sub = row
        while True:
            if sub != row:
                self.assertIsNone(failure(sub, endpoint))
            if sub == 0:
                break
            sub = (sub - 1) & row


if __name__ == "__main__":
    unittest.main()
