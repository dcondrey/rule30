import unittest

from capture_deletion_bank import audit
from defect_rank import normalize
from unit_deletion_signature import independent
from zero_suffix import cap_states


class CaptureDeletionBankTest(unittest.TestCase):
    def test_an_admissible_unit_precedes_every_deleted_world_capture(self):
        result = audit()
        self.assertEqual(result["minimized_seed"], 138)
        self.assertEqual(result["original_states"], [[0, "138"], [1, "16"]])
        self.assertEqual(result["captured_columns"], [[], []])
        self.assertEqual((result["credit_before"], result["credit_after"]), (0, -1))
        self.assertEqual([p["initial_sigma"] for p in result["deletion_worlds"]], [0, 1, 0])
        self.assertEqual(result["physical_stop"]["stop"], 3)
        self.assertEqual(result["historical_guard"], 26)

    def test_finite_initial_tails_preserve_the_capture_payment_counterexample(self):
        caps = cap_states()
        for tail in (1, 85):
            seed = 138 | (tail << 26)
            states = independent(seed, 3)
            self.assertEqual(normalize(seed)[0], 0)
            self.assertEqual(states[1][0] - states[0][0], 1)
            self.assertTrue(all(d >= 0 and c & 16383 not in caps for d, c in states[:3]))
            self.assertIn(states[3][1] & 16383, caps)
            for bit in range(seed.bit_length()):
                if seed >> bit & 1:
                    probe = independent(seed ^ (1 << bit), 1)
                    self.assertTrue(all(c & 16383 not in caps for d, c in probe))


if __name__ == "__main__":
    unittest.main()
