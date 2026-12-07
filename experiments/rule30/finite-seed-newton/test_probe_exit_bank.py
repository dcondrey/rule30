import unittest

from probe_exit_bank import audit
from unit_deletion_signature import independent
from zero_suffix import cap_states


class ProbeExitBankTest(unittest.TestCase):
    def test_two_units_precede_the_second_probe_exit(self):
        result = audit()
        self.assertEqual(result["minimized_seed"], 33674)
        self.assertEqual(result["unit_counts"], [0, 1, 2])
        self.assertEqual(result["exit_columns"], [[], [1], [1]])
        self.assertEqual((result["credit_before"], result["credit_after"]), (0, -1))
        self.assertEqual(result["unit_neighbor_rows"], {0: [1, 3, 7], 1: [1, 3, 7, 8, 9, 15]})
        self.assertIsNone(result["hall_failure"])
        self.assertEqual(result["physical_stop"]["stop"], 24)
        self.assertEqual(result["historical_guard"], 117)

    def test_finite_higher_tails_preserve_the_exit_payment_failure_and_capture(self):
        caps = cap_states()
        for tail in (1, 85):
            seed = 33674 | (tail << 117)
            original = independent(seed, 24)
            self.assertEqual([d for d, c in original[:3]], [0, 1, 2])
            self.assertTrue(all(d >= 0 and c & 16383 not in caps for d, c in original[:24]))
            self.assertIn(original[24][1] & 16383, caps)
            exited = []
            for bit in range(seed.bit_length()):
                if seed >> bit & 1:
                    probe = independent(seed ^ (1 << bit), 2)
                    if any(d < 0 or c & 16383 in caps for d, c in probe):
                        exited.append(bit)
            self.assertEqual(exited, [1])


if __name__ == "__main__":
    unittest.main()
