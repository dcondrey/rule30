from __future__ import annotations

import json
from pathlib import Path
import unittest

from first_double_guard import CERTIFICATE, verify


HERE = Path(__file__).resolve().parent


class FirstDoubleGuardTests(unittest.TestCase):
    def test_complete_consumption_roots_and_zero_closure(self):
        report = verify()
        self.assertEqual(report, json.loads(
            (HERE / "first-double-guard-verification.json").read_text()))
        self.assertEqual((report["root_heads"], report["guard_heads"]), (747, 2945))
        self.assertEqual(report["consumption_source_cones"], 24576)
        self.assertEqual(report["checked_extensions"], 47120)
        self.assertEqual(report["double_selectors_in_guard"], 0)

    def test_removing_a_real_consumption_root_is_rejected(self):
        certificate = json.loads(CERTIFICATE.read_text())
        certificate["forward_closed_heads"].remove(34)
        certificate["visited_count"] -= 1
        with self.assertRaisesRegex(AssertionError, "missing consumption root 34"):
            verify(certificate)


if __name__ == "__main__":
    unittest.main()
