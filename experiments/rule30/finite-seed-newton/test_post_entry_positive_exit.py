from __future__ import annotations

import unittest

from post_entry_positive_exit import cap_absorption, numbered_formula, verify
from verify import numbered_rows
from zero_suffix import DRIVE


class PostEntryPositiveExitTests(unittest.TestCase):
    def test_both_positive_exits_are_independently_excluded(self):
        self.assertEqual(verify(), {"variables": 3735, "clauses": 29044,
                                    "checked_RUP_additions": 47376})
        self.assertEqual(cap_absorption()["complete_cones"], 240)

    def test_numbered_precondition_satisfies_all_but_the_positive_exit(self):
        variables, clauses = numbered_formula()
        values = [None]
        for time, row in enumerate(numbered_rows(114826, 44, DRIVE)):
            full = list(row)
            self.assertLessEqual(len(full), 61 + time)
            values.extend(full + [0] * (61 + time - len(full)))
        self.assertEqual(len(values), variables + 1)

        def satisfied(clause):
            return any(bool(values[abs(x)]) == (x > 0) for x in clause)

        self.assertTrue(all(satisfied(c) for c in clauses[:-14]))
        self.assertFalse(all(satisfied(c) for c in clauses[-14:]))


if __name__ == "__main__":
    unittest.main()
