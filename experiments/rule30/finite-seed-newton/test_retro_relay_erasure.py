import unittest

from retro_relay_erasure import audit


class RetroRelayErasureTest(unittest.TestCase):
    def test_full_inverse_failure_and_improper_shift_are_distinct_obstructions(self):
        report = audit()
        self.assertEqual((report["row"], report["sigma"]), (1154, 1))
        self.assertEqual(report["source_heights"], [0, 0])
        self.assertEqual((report["actual_image_width"], report["target_width"]), (99, 92))
        self.assertEqual(report["required_initial_eta"], 4)
        self.assertEqual(report["first_inverse_failure"]["reverse_step"], 1)
        self.assertEqual(report["target_matches"], 0)
        self.assertEqual((report["first_game_exit"], report["exit_kind"]), (29, "negative"))
        higher = report["extra_initial_relay"]
        self.assertEqual(higher["inverse_initial_row"], 1154)
        self.assertEqual(higher["inverse_sigma"], 1)
        self.assertFalse(higher["is_proper_submask"])
