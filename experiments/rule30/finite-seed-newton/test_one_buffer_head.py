import unittest

from pysat.solvers import Cadical153

from one_buffer_head import build, check_fixture


class OneBufferHeadTest(unittest.TestCase):
    def test_all_one_buffer_critical_bodies_have_a_head_neighbor_at_source21(self):
        encoding, flags, _ = build()
        fixture = check_fixture(encoding, flags)
        self.assertEqual(fixture["initial_sigmas"], [1, 0])
        self.assertEqual(fixture["zero_counter_blocks"], [1, 2, 3, 4, 5, 6, 18, 19, 20, 21])
        self.assertEqual(fixture["unit_indicators"], [True, False])
        encoding.clause(encoding.world_units[1])
        with Cadical153(bootstrap_with=encoding.clauses) as solver:
            self.assertFalse(solver.solve())


if __name__ == "__main__":
    unittest.main()
