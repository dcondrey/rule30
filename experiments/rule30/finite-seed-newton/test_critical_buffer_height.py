import unittest

from critical_buffer_height import audit


class CriticalBufferHeightTest(unittest.TestCase):
    def test_proper_survivors_keep_their_actual_sigma_under_relay_lifting(self):
        result = audit()
        self.assertEqual((result["proper_initial_sigma"], result["lifted_initial_sigma"]), (1, 3))
        self.assertEqual(result["debt_shift"], 2)
        self.assertEqual(result["minimum_admissible_buffer"], 3)
        self.assertLessEqual(result["critical_extinction"], result["buffer5_extinction"])
