import unittest

from pysat.solvers import Cadical153

from early_chronological_degree import (EarlyDegreeEncoding, add_bound,
                                        check_fixture)


class EarlyChronologicalDegreeTest(unittest.TestCase):
    def test_selection_includes_histories_that_exit_after_the_failure_endpoint(self):
        reports = check_fixture(EarlyDegreeEncoding())
        selected = {(row["seed"], row["selected_endpoint"]): row["unit_count"] for row in reports}
        self.assertEqual(len(reports), 12)
        self.assertEqual(selected[(138, 1)], 1)
        self.assertEqual(selected[(4386, 15)], 2)
        self.assertEqual(selected[(33674, 7)], 3)
        self.assertEqual(selected[(4454, 21)], 3)

    def test_partial_survivor_is_removed_by_a_shared_input_neighbor(self):
        encoding = EarlyDegreeEncoding()
        seed, endpoint = 33674, 2
        fixed = [literal if seed >> bit & 1 else -literal
                 for bit, literal in enumerate(encoding.initial)]
        fixed.extend(literal if k <= endpoint else -literal
                     for k, literal in enumerate(encoding.active) if type(literal) is int)
        edges = [encoding.conjunction([encoding.initial[1], encoding.neg(encoding.world_units[1])])]
        add_bound(encoding, edges)
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertTrue(solver.solve(assumptions=fixed))
        encoding.add_world(3)
        edges.append(encoding.conjunction([encoding.initial[3], encoding.neg(encoding.world_units[3])]))
        add_bound(encoding, edges)
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve(assumptions=fixed))


if __name__ == "__main__":
    unittest.main()
