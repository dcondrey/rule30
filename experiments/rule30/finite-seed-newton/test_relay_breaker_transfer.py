import unittest

from relay_breaker_transfer import audit


class RelayBreakerTransferTest(unittest.TestCase):
    def test_stopping_guards_exclude_every_finite_tail_in_the_constructor(self):
        report = audit()
        self.assertEqual(report["uniform_game_exit_bound"], 11)
        cases = report["cases"]
        self.assertEqual([case["physical_stop"]["initial_guard"] for case in cases],
                         [13, 41, 21, 29, 13])
        self.assertEqual([case["first_game_exit"] for case in cases], [4, 11, 6, 8, 4])
        for case in cases:
            self.assertEqual(case["physical_stop"]["unit_indices"], [])
            self.assertEqual(case["original_debts"], [0] * case["first_game_exit"] + [-1])
            self.assertFalse(case["original_source2_unit"])
            self.assertTrue(case["deleted_source2_unit"])
            self.assertEqual(case["deleted_initial_sigma"], 10)


if __name__ == "__main__":
    unittest.main()
