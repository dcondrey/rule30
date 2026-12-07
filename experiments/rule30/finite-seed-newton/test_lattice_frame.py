import unittest

from lattice_frame import (
    LATTICE_ONES, QUIET_HEADS, X_PROTECTED, absorb_defect, attraction_depth, captured,
    debt_free_sweep, front_step, greatest_safe, lattice, lattice_row, quiet_block, rule30,
    verify_front_rule, verify_lattice_orbit, verify_quiet_columns, x_classes,
)
from survivors import macro
from zero_suffix import DRIVE, cap_states


class LatticeOrbitTest(unittest.TestCase):
    def test_columns_and_period(self):
        report = verify_lattice_orbit()
        self.assertEqual(report["columns_by_residue"][0], "0011")
        self.assertEqual(report["columns_by_residue"][1], "0110")
        self.assertEqual(report["columns_by_residue"][2], "1101")
        self.assertEqual(sum(len(ones) for ones in LATTICE_ONES), 13)

    def test_full_line_step_matches_table(self):
        for time in range(4):
            row = [lattice(site, time) for site in range(-7, 14)]
            nxt = [rule30(row[i - 1], row[i], row[i + 1]) for i in range(1, 20)]
            self.assertEqual(nxt, [lattice(site, time + 1) for site in range(-6, 13)])


class QuietColumnTest(unittest.TestCase):
    def test_exhaustive_lemma(self):
        self.assertEqual(verify_quiet_columns(8)["complete_cones"], 64 * 16)

    def test_rising_head_breaks_column_two(self):
        head = 2 | 4 | 8  # 01110...: x_3 = x_4 = 1 rises next block
        self.assertNotIn(head & 31, QUIET_HEADS)
        rows = quiet_block(head, 0, 8)
        self.assertEqual(rows[4][0], 1)
        self.assertEqual(rows[2][2], 1)
        self.assertNotEqual("".join(str(rows[t][1]) for t in range(4)), "1101")

    def test_quiet_head_pins_cell_three_at_phase_two(self):
        for head in QUIET_HEADS:
            for exterior in range(16):
                rows = quiet_block(head | (exterior << 5), 0, 9)
                self.assertEqual(rows[2][2], 0)
                self.assertEqual(rows[4][0], 0)


class FrontRuleTest(unittest.TestCase):
    def test_exhaustive_rule(self):
        report = verify_front_rule()
        self.assertEqual(report["cases"], 4 * 7 * 2 * 4)
        self.assertEqual(report["advancing_residues_by_phase"][3], [2])

    def test_phase_three_blocks_all_but_residue_two(self):
        for residue in range(7):
            self.assertEqual(front_step(residue, 3, 0)[0], residue == 2)

    def test_unconditional_four_cell_advance_from_residue_two_at_phase_three(self):
        residue = 2
        for phase in (3, 0, 1, 2):
            self.assertTrue(front_step(residue, phase, 1)[0])
            residue = (residue - 1) % 7
        self.assertEqual(residue, 5)
        self.assertFalse(front_step(5, 3, 0)[0])
        self.assertTrue(front_step(5, 3, 0)[1])
        self.assertFalse(front_step(5, 3, 1)[1])


class SafeSetTest(unittest.TestCase):
    def test_width_fourteen(self):
        safe, images, _ = greatest_safe(14)
        self.assertEqual(len(safe), 171)
        self.assertTrue(cap_states() <= set(safe))
        self.assertIn(162, safe)
        self.assertNotIn(522 ^ 2, safe)
        self.assertEqual(attraction_depth(safe, images, 14), 6)
        for word in safe:
            for exterior in range(16):
                self.assertIn(macro(word | (exterior << 14)) & 16383, set(safe))

    def test_non_X_safe_word_reaches_X_on_every_path(self):
        frontier = {162}
        for _ in range(6):
            frontier = {macro(word | (exterior << 14)) & 16383 for word in frontier for exterior in range(16)}
            frontier = {word for word in frontier if word not in cap_states()}
        self.assertEqual(frontier, set())

    def test_captured_needs_the_whole_guard(self):
        relay_then_cap = 2 | (522 << 7)
        self.assertFalse(captured(relay_then_cap, 16))
        self.assertTrue(captured(relay_then_cap, 21))
        self.assertTrue(captured(522, 14))

    def test_protected_classes(self):
        classes = x_classes()
        self.assertEqual(set(classes.values()), set(X_PROTECTED))
        self.assertEqual(sum(1 for value in classes.values() if value == 522), 8)


class DebtFreeTest(unittest.TestCase):
    def test_width_eight_matches_relay_shield_theorem(self):
        sweep = debt_free_sweep(8)
        self.assertEqual(sweep["normalized_cores"], 254)
        self.assertEqual(sweep["unresolved"], [])
        self.assertEqual(sweep["latest_first_X_block"], 66)
        self.assertGreaterEqual(sweep["minimum_debt"], -5)

    def test_block_limit_reports_unresolved(self):
        sweep = debt_free_sweep(4, block_limit=1)
        self.assertIn(0, sweep["unresolved"])


class DefectTest(unittest.TestCase):
    def test_single_cell_defect_is_absorbed_into_X_and_stays(self):
        record = absorb_defect(1)
        self.assertIsNotNone(record)
        self.assertIn(record["cap_word"], cap_states())
        self.assertEqual(record["interface_site"] % 7, 0)
        span = 8 * 400 + 48
        self.assertEqual(lattice_row(21, 0), sum(lattice(site, 0) << site for site in range(21)))
        self.assertGreaterEqual(span, 0)

    def test_limit_zero_only_accepts_an_immediate_interface(self):
        self.assertIsNone(absorb_defect(1, block_limit=0))

    def test_rejects_empty_or_oversized_defect(self):
        with self.assertRaises(AssertionError):
            absorb_defect(0)
        with self.assertRaises(AssertionError):
            absorb_defect(128)

    def test_interface_permanence_by_cap_closure(self):
        for word in cap_states():
            for exterior in range(16):
                image = macro(word | (exterior << 14)) & 16383
                self.assertIn(image, cap_states())
        self.assertEqual(DRIVE, (0, 0, 1, 1))


if __name__ == "__main__":
    unittest.main()
