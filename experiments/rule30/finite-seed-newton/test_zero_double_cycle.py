from __future__ import annotations

import json
from pathlib import Path
import unittest

from zero_double_cycle import CERTIFICATE, verify


HERE = Path(__file__).resolve().parent


class ZeroDoubleCycleTests(unittest.TestCase):
    def test_rank_obstruction_and_shared_tail_incompatibility(self):
        report = verify()
        self.assertEqual(report, json.loads(
            (HERE / "zero-double-cycle-verification.json").read_text()))
        self.assertEqual(report["strict_rank_drops_required"], 1)
        self.assertEqual([len(level["parents"]) for level in report["joint_levels"]], [3, 0])
        self.assertFalse(report["joint_realization"])

    def test_truncating_a_complete_local_successor_is_rejected(self):
        certificate = json.loads(CERTIFICATE.read_text())
        certificate["local_edge_witnesses"][1]["complete_successor"] = 163362
        with self.assertRaisesRegex(AssertionError, "lost complete successor"):
            verify(certificate)


if __name__ == "__main__":
    unittest.main()
