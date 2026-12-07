import unittest

from pysat.solvers import Cadical153

from one_buffer_plateau import BASE_MASK, INPUT_WIDTH, ZERO_POSITIONS
from plateau_unit_row import PlateauEncoding, check_base
from verify_one_buffer_plateau import check_default_formula


class OneBufferPlateauTest(unittest.TestCase):
    def test_the_critical_buffer_constructor_is_excluded_and_prior_formula_is_preserved(self):
        self.assertEqual(check_default_formula(),
                         "4a84762c9679f513ddd0002b8c2286e328444edb9e1a030be2d0d528219340e1")
        fixture = check_base(PlateauEncoding(INPUT_WIDTH))
        self.assertEqual(sum(fixture["numbered_cells_compared"].values()), 109470)
        encoding = PlateauEncoding(INPUT_WIDTH, BASE_MASK, ZERO_POSITIONS)
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve())


if __name__ == "__main__":
    unittest.main()
