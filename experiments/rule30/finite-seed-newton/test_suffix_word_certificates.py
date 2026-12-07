from __future__ import annotations

from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from first_fresh_key import RUPChecker, check_proof
from suffix_word_certificate import complete_proof, verify


class SuffixWordCertificateTests(unittest.TestCase):
    def test_all_six_numbered_refutations(self):
        for continued in (False, True):
            report = verify(continued)
            self.assertEqual([case["zeros"] for case in report["cases"]], [0, 1, 2])
            self.assertTrue(all(case["checked_RUP_additions"] > 0 for case in report["cases"]))

    def test_deferred_producer_step_needs_a_checked_derivation(self):
        clauses = [tuple(sign * (j + 1) for j, sign in enumerate(signs))
                   for signs in product((-1, 1), repeat=3)]
        self.assertFalse(RUPChecker(3, clauses).proves((1,)))
        with TemporaryDirectory() as directory:
            proof = Path(directory) / "deferred.drat"
            proof.write_text("1 0\n1 2 0\n1 -2 0\n-1 2 0\n-1 -2 0\n0\n")
            complete_proof(proof, 3, clauses)
            self.assertGreater(check_proof(3, clauses, proof), 0)

    def test_satisfiable_formula_cannot_get_an_empty_certificate(self):
        with TemporaryDirectory() as directory:
            proof = Path(directory) / "invalid.drat"
            proof.write_text("1 0\n0\n")
            with self.assertRaises(AssertionError):
                complete_proof(proof, 2, [(1, 2)])


if __name__ == "__main__":
    unittest.main()
