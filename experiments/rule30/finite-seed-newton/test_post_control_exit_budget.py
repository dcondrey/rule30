import json
from pathlib import Path
import unittest

from defect_rank import assemble
from post_control_exit_budget import analyze, at_endpoint
from zero_suffix import Stop


HERE = Path(__file__).resolve().parent


class PostControlExitBudgetTest(unittest.TestCase):
    def test_sigma_is_retained_and_post_extinction_units_are_counted(self):
        normalized = analyze(4386)
        self.assertEqual((normalized["sigma"], normalized["extinction"], normalized["late_units"]),
                         (0, 12, 1))
        lifted = analyze(assemble(5, 1))
        self.assertEqual((lifted["sigma"], lifted["extinction"], lifted["late_units"]),
                         (5, 19, 3))
        self.assertFalse(normalized["violates"])
        self.assertFalse(lifted["violates"])

    def test_a_pruned_tail_retains_a_proper_control_until_the_original_exit(self):
        encoded = json.loads((HERE / "initial-bit-certificate.json").read_text())["levels"][0][0]
        witness = Stop(int(encoded["seed"]), encoded["kind"], encoded["block"], encoded["prefix_width"])
        extended = witness.seed | (1 << witness.cone_width)
        original = analyze(extended)
        prefix = analyze(witness.seed)
        self.assertEqual(original["first_exit"], prefix["first_exit"])
        observed = at_endpoint(extended, original["first_exit"] - 1)
        self.assertFalse(observed["extinction_observed"])
        self.assertEqual(observed["surviving_proper_control"], witness.seed)
