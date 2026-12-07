import unittest

from joint_unit_capacity import audit, unit_counts
from unit_deletion_signature import independent
from zero_suffix import cap_states


class JointUnitCapacityTest(unittest.TestCase):
    def test_one_bit_creates_two_units_while_both_histories_are_admissible(self):
        result = audit()
        self.assertEqual((result["base"], result["child"], result["added_bit"]), (33546, 33674, 7))
        self.assertEqual(result["initial_sigmas"], [0, 0])
        self.assertEqual(result["unit_counts"], [[0, 0, 0], [0, 1, 2]])
        self.assertEqual(result["one_bit_credit"], [1, 0, -1])
        self.assertEqual(result["first_violated_endpoint"], 2)
        self.assertEqual(result["historical_guard"], 120)
        self.assertEqual(result["shared_tail_guard"], 117)
        self.assertEqual(result["joint_unit_counts_at7"], [0, 3])
        self.assertEqual(result["repeated_unit_intervals_at_sources1_and6"], [[1, 2], [1, 2]])

    def test_shared_finite_higher_tails_preserve_the_joint_capacity_counterexample(self):
        caps = cap_states()
        for tail in (1, 85):
            parent = 33546 | (tail << 117)
            child = parent | (1 << 7)
            histories = [independent(row, 2) for row in (parent, child)]
            self.assertTrue(all(d >= 0 and c & 16383 not in caps for h in histories for d, c in h))
            self.assertEqual([unit_counts(h)[-1] for h in histories], [0, 2])
            complete_child = independent(child, 24)
            self.assertTrue(all(d >= 0 and c & 16383 not in caps for d, c in complete_child[:24]))
            self.assertIn(complete_child[24][1] & 16383, caps)
            parent7 = independent(parent, 7)
            self.assertTrue(all(d >= 0 and c & 16383 not in caps for d, c in parent7))
            self.assertEqual([unit_counts(parent7)[-1], unit_counts(complete_child[:8])[-1]], [0, 3])


if __name__ == "__main__":
    unittest.main()
