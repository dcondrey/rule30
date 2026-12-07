import unittest

from debt_control_refund import audit


class DebtControlRefundTest(unittest.TestCase):
    def test_both_control_summaries_repeat_after_a_paid_unit_and_refund(self):
        result = audit()
        self.assertEqual(result["short_return_endpoints"], [14, 16])
        self.assertEqual([state[1] for state in result["short_return_states"]], [0, 1, 0])
        self.assertEqual(result["truth_B_at_return"], [[0] * 15 + [1]] * 2)
        self.assertEqual(result["truth_C"], [[0] * 15 + [1]] * 2)
        self.assertEqual(result["first_resource_increase"]["source"], 10)
        self.assertEqual(result["first_resource_increase"]["failed_nonincrease"], [2, 1])
        self.assertEqual(result["later_refunds"], [
            {"source": 15, "endpoint": 16, "before": 0, "after": 1,
             "increment": 1, "negative_exit_within": 6}])


if __name__ == "__main__":
    unittest.main()
