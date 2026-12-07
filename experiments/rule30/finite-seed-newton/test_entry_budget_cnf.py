import unittest

from pysat.solvers import Cadical153

from entry_budget_cnf import EntryEncoding, check_switches, extract_proof


class EntryBudgetCNFTest(unittest.TestCase):
    def test_numbered_entry_literals_match_the_named_complete_histories(self):
        reports = {report["seed"]: report for report in check_switches(EntryEncoding())}
        self.assertEqual(reports[138]["entry_endpoints"], [2])
        self.assertEqual(reports[4454]["entry_endpoints"], [2, 17, 22])
        self.assertEqual(reports[9626]["entry_endpoints"], [8])

    def test_extraction_flushes_the_complete_binary_empty_clause(self):
        encoding = EntryEncoding()
        encoding.add_budget()
        fixed = [[bit if 138 >> j & 1 else -bit] for j, bit in enumerate(encoding.initial)]
        with Cadical153(bootstrap_with=[*encoding.clauses, *fixed], with_proof=True) as solver:
            self.assertFalse(solver.solve())
            proof = extract_proof(solver)
            self.assertEqual(proof[-1], "0")
            solver.prfile.seek(0)
            self.assertTrue(solver.prfile.read().endswith(b"a\x00"))


if __name__ == "__main__":
    unittest.main()
