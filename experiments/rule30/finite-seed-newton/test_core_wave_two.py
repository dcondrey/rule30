import unittest

from core_wave_two import audit


class CoreWaveTwoTest(unittest.TestCase):
    def test_every_spatial_tail_is_excluded_from_the_two_block_net_one_wave(self):
        result = audit()
        self.assertEqual(result["independent_numbered_bulk_cones"], 131072)
        self.assertEqual(result["cycle_count"], 6)
        self.assertEqual(result["cycle_states"], 124)
        self.assertEqual(result["normalized_head01_cycle_states"], 28)
        self.assertEqual(result["boundary_matches"], 0)
        witness = result["rejected_boundary_witness"]
        self.assertEqual(witness["cycle_phase"]["state"], 34574)
        self.assertEqual(witness["minimal_finite_seed"], 14)
        self.assertEqual(witness["first_bad_boundary_cell"], 5)
        self.assertEqual(witness["first_game_exit"], 2)

    def test_two_block_net_one_gain_changes_the_certified_finite_prefix(self):
        from unit_deletion_signature import independent
        for seed in (3814, 3814 + (1 << 100)):
            states = independent(seed, 2)
            self.assertEqual([d for d, _ in states], [0, 1, 1])
            self.assertNotEqual(states[0][1] & ((1 << 23) - 1), states[2][1] & ((1 << 23) - 1))


if __name__ == "__main__":
    unittest.main()
