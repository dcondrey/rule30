from __future__ import annotations

import json
from pathlib import Path
import unittest

from defect_rank import assemble, normalize
from post_entry_unit_word import DEBTS, verify, verify_precondition
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


class PostEntryUnitWordTests(unittest.TestCase):
    def test_independent_head_free_word_refutation(self):
        self.assertEqual(verify(), {"variables": 4230, "clauses": 32932,
                                    "checked_RUP_additions": 49143})

    def test_precondition_and_complete_finite_exit_cylinder(self):
        report = verify_precondition()
        self.assertEqual(report, json.loads((HERE / "post-entry-unit-precondition.json").read_text()))
        self.assertEqual([d for d, _ in report["orbit"][:11]], list(DEBTS[:-1]))
        self.assertEqual((report["exit_kind"], report["first_exit"]), ("X", 24))
        self.assertEqual(report["raw_checker"], {"kind": "cap", "block": 24})
        for added_bit in (114, 174):
            seed = report["seed"] | (1 << added_bit)
            orbit = debt_orbit(seed, 24)
            numbered = []
            for time, row in enumerate(numbered_rows(assemble(2, seed), 96, DRIVE)):
                if time % 4:
                    continue
                layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
                numbered.append((layers - 2, core))
            self.assertEqual(numbered, list(orbit))
            self.assertEqual([d for d, _ in orbit], [d for d, _ in report["orbit"]])
            self.assertTrue(all(v & 16383 not in cap_states() for _, v in orbit[:-1]))
            self.assertIn(orbit[-1][1] & 16383, cap_states())


if __name__ == "__main__":
    unittest.main()
