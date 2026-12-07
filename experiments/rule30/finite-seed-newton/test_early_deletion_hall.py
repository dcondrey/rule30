import unittest

from pysat.solvers import Cadical153

from early_deletion_hall import EarlyHallEncoding


class EarlyDeletionHallTest(unittest.TestCase):
    def test_no_hall_deficiency_at_the_first_three_sources(self):
        encoding = EarlyHallEncoding()
        encoding.add_deficiency()
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve())

    def test_no_buffered_early_hall_deficiency_below_the_proved_relay_bound(self):
        encoding = EarlyHallEncoding(117, 4)
        encoding.add_deficiency()
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve())


if __name__ == "__main__":
    unittest.main()
