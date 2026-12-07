import unittest

from defect_rank import assemble, normalize
from unit_deletion_signature import independent
from zero_block_capture import audit
from zero_suffix import cap_states


class ZeroBlockCaptureTest(unittest.TestCase):
    def test_exact_cap_table_retains_every_two_step_exception(self):
        result = audit()
        expected = {0, 2, 6, 10, 18, 26, 32, 34, 38, 42, 50, 58, 66, 70, 74, 82, 90,
                    96, 98, 102, 106, 114, 122, 130, 134, 138, 146, 154, 160, 162,
                    166, 170, 178, 186, 194, 198, 202, 210, 218, 224, 226, 230,
                    234, 242, 250}
        self.assertEqual(set(result["captured_prefixes"]), expected)
        self.assertEqual(set(result["noncaptured_prefixes"]), set(range(256)) - expected)
        self.assertEqual(result["preceding_relay_exception_parities"], [])
        self.assertEqual(result["least_failed_prefix"], 1)
        self.assertEqual([d for d, _ in result["least_counterexample_states"]], [0, -1, -1])

    def test_two_common_columns_cover_the_recorded_repeated_core9_units(self):
        seed = assemble(3, 9)
        original = independent(seed, 22)
        units = [k for k in range(22) if original[k + 1][0] - original[k][0] == 1]
        self.assertEqual(units, [6, 21])
        for ordinal, bit in enumerate((1, 8)):
            probe = seed ^ (1 << bit)
            self.assertEqual(normalize(probe)[0], ordinal)
            states = independent(probe, 22)
            self.assertTrue(states[2][1] & 16383 in cap_states())
            self.assertTrue(all(states[k + 1][0] - states[k][0] != 1 for k in range(22)))


if __name__ == "__main__":
    unittest.main()
