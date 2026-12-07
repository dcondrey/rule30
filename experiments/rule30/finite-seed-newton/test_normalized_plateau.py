import unittest

from pysat.solvers import Cadical153

from normalized_plateau import build
from plateau_unit_row import check_base


class NormalizedPlateauTest(unittest.TestCase):
    def test_two_shared_deletions_exclude_every_normalized_source21_empty_row(self):
        encoding = build()
        fixture = check_base(encoding)
        self.assertEqual(fixture["numbered_cells_compared"], {"None": 56604, "1": 56604})
        encoding.add_world(3)
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve())


if __name__ == "__main__":
    unittest.main()
