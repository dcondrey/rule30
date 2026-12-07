import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from double_highest_source2 import DoubleEncoding, HERE, PREFIX, fixture_check


class DoubleHighestSource2Test(unittest.TestCase):
    def test_current_formula_is_bound_to_the_independently_verified_refutation(self):
        report = json.loads((HERE / f"{PREFIX}-verification.json").read_text())
        self.assertFalse(report["satisfiable"])
        self.assertEqual(report["checker_exit_code"], 0)
        self.assertIn("s VERIFIED", (HERE / f"{PREFIX}-drat-check.log").read_text())
        encoding = DoubleEncoding()
        self.assertEqual([case["erased_first_exit_through2"] for case in fixture_check(encoding)], [None, None])
        encoding.clause(encoding.counter)
        with TemporaryDirectory(prefix="rule30-double-formula-test-") as directory:
            formula = Path(directory) / "formula.cnf"
            encoding.write(formula)
            self.assertEqual(hashlib.sha256(formula.read_bytes()).hexdigest(), report["formula_sha256"])
        proof = HERE / f"{PREFIX}-proof.drat"
        self.assertEqual(hashlib.sha256(proof.read_bytes()).hexdigest(), report["proof_sha256"])
