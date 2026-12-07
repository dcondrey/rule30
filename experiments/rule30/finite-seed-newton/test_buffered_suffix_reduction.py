from __future__ import annotations

import json
from pathlib import Path
import unittest

from buffered_suffix_reduction import audit


HERE = Path(__file__).resolve().parent


class BufferedSuffixReductionTests(unittest.TestCase):
    def test_buffered_cut_and_zero_return_exclusion(self):
        report = audit()
        self.assertEqual(report, json.loads((HERE / "buffered-suffix-reduction-verification.json").read_text()))
        cases = {case["raw_row"]: case for case in report["cases"]}
        cut = next(cut for cut in cases[336507429606]["accepted"]
                   if (cut["start"], cut["endpoint"]) == (3, 4))
        self.assertEqual((cut["child_raw_row"], cut["child_core"], cut["retained_buffer"]),
                         (4904450, 38316, 1))
        self.assertEqual((cut["floor_debt"], cut["child_width"], cut["width_drop"],
                          cut["spent_units"], cut["child_allowance"]), (4, 23, 16, 1, 5))
        self.assertNotEqual(cut["child_core"] & 3, 2)
        late = [cut for cut in cases[336507429606]["accepted"] if cut["endpoint"] == 23]
        self.assertEqual(len(late), 1)
        self.assertEqual((late[0]["start"], late[0]["retained_buffer"], late[0]["child_raw_row"],
                          late[0]["child_width"], late[0]["spent_units"], late[0]["child_allowance"]),
                         (2, 1, 5335151362, 33, 1, 8))
        old_orbit = json.loads((HERE / "immediate-unit-pair-verification.json").read_text())["orbit"]
        self.assertEqual(old_orbit[23][0] - old_orbit[22][0], 1)
        first_failure = next(k for k in range(2, 24) if old_orbit[k][0] < old_orbit[2][0])
        self.assertEqual((first_failure, old_orbit[first_failure][0], old_orbit[2][0]), (19, 2, 3))
        rejected = next(cut for cut in cases[4454]["rejected"]
                        if (cut["start"], cut["endpoint"]) == (2, 3))
        self.assertEqual((rejected["floor_debt"], rejected["child_width"],
                          rejected["first_failed_condition"]), (0, 21, "strict_width_descent"))
        self.assertEqual((cases[1154]["sigma"], cases[1154]["core"],
                          cases[1154]["first_game_exit"]), (1, 9, 29))


if __name__ == "__main__":
    unittest.main()
