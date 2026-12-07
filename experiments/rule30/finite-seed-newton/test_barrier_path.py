from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from barrier_path import CERTIFICATE, PROOF, local_edges, numbered_formula, verify
from first_fresh_key import check_proof


class BarrierPathTests(unittest.TestCase):
    def test_independent_shared_tail_refutation(self):
        self.assertEqual(verify(), {"variables": 3608, "clauses": 28204,
                                    "checked_RUP_additions": 11539})

    def test_every_relaxed_edge_has_a_finite_realization(self):
        local = local_edges()
        self.assertEqual(local, json.loads(CERTIFICATE.read_text())["local_edge_checks"])
        self.assertEqual(len(local["individual_edges"]), 8)
        self.assertEqual(local["final_restoration"],
                         {"parent": 520330, "child": 63336, "delta": 1})

    def test_certificate_requires_a_checked_empty_clause(self):
        saved = json.loads(CERTIFICATE.read_text())
        variables, clauses = numbered_formula()
        order = saved["literal_map"]
        renamed = [tuple((1 if x > 0 else -1) * order[abs(x) - 1] for x in c)
                   for c in clauses]
        with TemporaryDirectory() as directory:
            truncated = Path(directory) / "truncated.drat"
            lines = PROOF.read_text().splitlines()
            self.assertEqual(lines[-1], "0")
            truncated.write_text("\n".join(lines[:-1]) + "\n")
            with self.assertRaisesRegex(AssertionError, "missing checked empty clause"):
                check_proof(variables, renamed, truncated)


if __name__ == "__main__":
    unittest.main()
