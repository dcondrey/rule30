import unittest

from monomial_control_witness import pool
from post_control_exit_budget import first_exit
from unit_deletion_signature import independent


class MonomialControlWitnessTest(unittest.TestCase):
    def test_equal_height_units_outlive_every_restricted_proper_control(self):
        states = independent(577242250, 47)
        self.assertEqual(first_exit(states), 47)
        self.assertEqual((states[22][0], states[39][0]), (0, 0))
        self.assertEqual(states[23][0] - states[22][0], 1)
        self.assertEqual(states[40][0] - states[39][0], 1)
        self.assertTrue(all(states[k + 1][0] - states[k][0] != 1 for k in range(23, 39)))
        controls = pool(577242250)
        self.assertEqual(len(controls), 17)
        exits = [first_exit(independent(p, 22)) for p in controls]
        self.assertTrue(all(stopped is not None and stopped <= 17 for stopped in exits))
        self.assertIsNone(first_exit(independent(575145098, 22)))
