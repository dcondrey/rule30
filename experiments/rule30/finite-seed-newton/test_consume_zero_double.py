from __future__ import annotations

import json
from pathlib import Path
import unittest

from consume_zero_double import verify


HERE = Path(__file__).resolve().parent


class ConsumeZeroDoubleTests(unittest.TestCase):
    def test_all_twenty_eight_incoming_cones_exclude_consumption(self):
        report = verify()
        self.assertEqual(report, json.loads(
            (HERE / "consume-zero-double-verification.json").read_text()))
        self.assertEqual(report["forbidden_changes"], [-1, 0, 2])
        self.assertEqual(report["target_count"], 28)
        self.assertTrue(all(not case["eligible_preceding_cores"] for case in report["cases"]))
        self.assertIn(163362, [case["target"] for case in report["cases"]])


if __name__ == "__main__":
    unittest.main()
