import unittest

from survival_cube import audit, control_cube
from unit_deletion_signature import independent
from zero_suffix import cap_states


class SurvivalCubeTest(unittest.TestCase):
    def test_full_control_cube_repeats_while_a_unit_is_created(self):
        result = audit()
        self.assertEqual(result["unit_counts"], [0, 1, 2])
        self.assertEqual(result["degrees"], [0, 1, 1])
        self.assertEqual(result["truth_A"][1], [mask & 1 for mask in range(64)])
        self.assertEqual(result["truth_A"][1], result["truth_A"][2])
        self.assertFalse(result["B_plateau"])
        self.assertEqual(result["first_violated_inequality"], [2, 1])
        self.assertEqual(result["shared_tail_guard"], 117)

    def test_finite_exterior_variables_are_inactive_on_the_sealed_cube(self):
        caps = cap_states()
        base = control_cube(33674, 2)
        for tail in (1, 3):
            seed = 33674 | (tail << 117)
            cube = control_cube(seed, 2)
            self.assertEqual(cube["truth_A"][1], cube["truth_A"][2])
            self.assertEqual(cube["ANF_A"], base["ANF_A"])
            self.assertEqual(cube["ANF_B"], base["ANF_B"])
            states = independent(seed, 24)
            self.assertTrue(all(debt >= 0 and core & 16383 not in caps
                                for debt, core in states[:-1]))
            self.assertIn(states[-1][1] & 16383, caps)


if __name__ == "__main__":
    unittest.main()
