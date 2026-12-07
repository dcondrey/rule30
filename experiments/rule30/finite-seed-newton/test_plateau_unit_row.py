import unittest

from pysat.solvers import Cadical153

from plateau_unit_row import PlateauEncoding, check_base
from unit_deletion_signature import independent


class PlateauUnitRowTest(unittest.TestCase):
    def test_complete_synchronous_worlds_exclude_the_source21_constructor(self):
        encoding = PlateauEncoding()
        fixture = check_base(encoding)
        self.assertEqual(fixture["first_microstep_cell3"], 0)
        self.assertEqual(sum(fixture["numbered_cells_compared"].values()), 108224)
        encoding.add_world(3)
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve())

    def test_the_four_cell_guard_forces_negative_debt_with_every_finite_exterior(self):
        for seed in (14, 14 + (1 << 100)):
            states = independent(seed, 2)
            self.assertEqual([debt for debt, _ in states], [0, 0, -1])


if __name__ == "__main__":
    unittest.main()
