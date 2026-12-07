from __future__ import annotations

import json
from pathlib import Path
import unittest

from zero_before_restoration import audit


HERE = Path(__file__).resolve().parent


class ZeroBeforeRestorationTests(unittest.TestCase):
    def test_quiet_roots_transfer_to_smaller_inputs_with_one_extra_relay(self):
        report = audit()
        self.assertEqual(report, json.loads(
            (HERE / "zero-before-restoration-verification.json").read_text()))
        double = next(case for case in report["cases"] if case["change"] == 2)
        self.assertEqual((double["p"], double["u"], double["v"], double["q"]),
                         (163362, 2434186, 2508, 321026))
        self.assertEqual((double["p_width"], double["q_width"],
                          double["q_is_quiet_root"]), (18, 19, True))
        self.assertEqual(double["p_orbit"][2][0], double["q_orbit"][0][0] + 1)
        unit = next(case for case in report["cases"] if case["source"] == 1154)
        self.assertEqual((unit["p_width"], unit["q_width"],
                          unit["p_allowance"], unit["q_allowance"]), (31, 32, 7, 8))
        self.assertTrue(all(endpoint["counter_excess_increment"] == 2
                            for endpoint in unit["endpoints"]))
        sources = {source["raw_row"]: source for source in report["sources"]}
        self.assertEqual(sources[1154]["repeated_unit_intervals_at_6_and_21"],
                         [[0, 1], [0, 1]])
        self.assertEqual(sources[18907394]["repeated_unit_intervals_at_6_and_21"],
                         [[2, 3], [2, 3]])
        self.assertEqual((sources[3814]["first_game_exit"],
                          sources[3814]["cases"]), (17, []))
        self.assertTrue(sources[4454]["cases"])
        self.assertEqual(sources[130]["core"], 1)


if __name__ == "__main__":
    unittest.main()
