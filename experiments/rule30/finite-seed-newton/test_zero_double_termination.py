from __future__ import annotations

import copy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from relay_noncrossing import compile_program
from zero_double_pairs import CERTIFICATE
from zero_double_termination import verify


HERE = Path(__file__).resolve().parent


class ZeroDoubleTerminationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.directory = TemporaryDirectory(prefix="rule30-zero-double-test-")
        cls.checker = Path(cls.directory.name) / "checker"
        compile_program("check_zero_double_outer.c", cls.checker)
        cls.certificate = json.loads(CERTIFICATE.read_text())

    @classmethod
    def tearDownClass(cls):
        cls.directory.cleanup()

    def test_complete_outer_cones_and_joint_pair_rank(self):
        report = verify(self.certificate, self.checker)
        self.assertEqual(report, json.loads(
            (HERE / "zero-double-termination-verification.json").read_text()))
        self.assertEqual(report["pair"]["nonempty_triples"], 11)
        self.assertEqual(report["outer"]["zero_cones"], 971008)
        self.assertEqual(report["outer"]["double_cones"], 1572864)
        self.assertEqual(report["maximum_head_potential"], 139)
        self.assertEqual(report["unit_wait_addend"], 418)

    def test_deleting_a_real_joint_history_is_rejected(self):
        certificate = copy.deepcopy(self.certificate)
        triple = next(t for t in certificate["triples"] if t["initial_prefixes"])
        triple["initial_prefixes"] = []
        with self.assertRaisesRegex(AssertionError, "triple classification mismatch"):
            verify(certificate, self.checker)

    def test_unpaid_double_across_the_outer_boundary_is_rejected(self):
        certificate = copy.deepcopy(self.certificate)
        target_rank = dict(certificate["outer_rank"])[196582]
        component = set(certificate["positive_component"])
        for entry in certificate["outer_rank"]:
            if entry[0] in component:
                entry[1] = target_rank
        with self.assertRaisesRegex(AssertionError, "outer"):
            verify(certificate, self.checker)


if __name__ == "__main__":
    unittest.main()
