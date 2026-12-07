import unittest

from front_kinematics import displacement
from gate_block import (
    X_LANDING, deciding_cylinders, evolve, index_walk, landing_rule, phase_one_cells, residue_3_gate_block,
    residue_4_block, scan_front, walks,
)
from lattice_frame import lattice


class ScanLawTest(unittest.TestCase):
    def test_scan_law_matches_numbered_gates_on_eight_cells(self):
        for phase in range(4):
            for residue in range(7):
                for pattern in range(256):
                    self.assertEqual(scan_front(phase, residue, pattern, 8), displacement(phase, residue, pattern, 8))

    def test_advance_exactly_when_the_lattice_left_of_the_front_is_zero(self):
        for phase in range(4):
            for residue in range(7):
                advances = {scan_front(phase, residue, pattern, 6) == -1 for pattern in range(64)}
                self.assertEqual(advances, {lattice(residue - 1, phase) == 0})


class ResidueFourBlockTest(unittest.TestCase):
    def test_landing_rule_and_phase_one_cells_on_every_four_cell_word(self):
        for word in range(16):
            d = [(word >> k) & 1 for k in range(4)]
            fronts, rows = evolve(4, word, 8, 2)
            site = fronts[0]
            self.assertEqual(fronts[2] - site, landing_rule(*d))
            self.assertEqual(tuple(rows[1][site + i] ^ lattice(site + i, 1) for i in range(1, 4)), phase_one_cells(*d))

    def test_phase_one_triple_110_is_unreachable_from_residue_4(self):
        triples = {phase_one_cells((w >> 0) & 1, (w >> 1) & 1, (w >> 2) & 1, (w >> 3) & 1) for w in range(16)}
        self.assertNotIn((1, 1, 0), triples)
        self.assertEqual(len(triples), 7)

    def test_x_landing_words_give_the_522_block(self):
        for prefix in X_LANDING:
            bits = [int(c) for c in prefix]
            for tail in range(1 << (10 - len(bits))):
                pattern = sum(b << i for i, b in enumerate(bits)) | (tail << len(bits))
                fronts, _ = evolve(4, pattern, 10, 4)
                self.assertEqual(tuple(f - fronts[0] for f in fronts), (0, -1, 2, 1, 2))

    def test_block_report_on_twelve_cells(self):
        report = residue_4_block(12)
        self.assertNotIn(4, report["responses"])
        self.assertEqual(report["deciding_cylinders"]["1"], ["101", "110", "11101"])
        self.assertTrue(all(c in report["deciding_cylinders"]["2"] for c in X_LANDING))
        self.assertEqual(report["phase_one_triples"], ["000", "001", "010", "011", "100", "101", "111"])

    def test_deciding_cylinders_on_a_toy_value_table(self):
        # value depends on the low two bits only; the third bit is read by nobody
        values = [[0, 1, 1, 2][p & 3] for p in range(8)]
        cylinders, truncated = deciding_cylinders(values, [True] * 8, 3)
        self.assertEqual(cylinders, {0: ["00"], 1: ["01", "10"], 2: ["11"]})
        self.assertEqual(truncated, 0)

    def test_residue_3_gate_lands_at_two_or_more(self):
        report = residue_3_gate_block(10)
        self.assertGreaterEqual(min(int(k) for k in report["block_by_landing"]), 2)
        self.assertIn("110", report["phase_one_triples"])


class IndexWalkTest(unittest.TestCase):
    def test_gate_free_walks(self):
        self.assertEqual(walks(4), [()])
        self.assertEqual(walks(6), [(-2,)])
        self.assertEqual(walks(5), [(-2,), (-2, -2, -2, -2)])
        self.assertEqual(walks(2), [(-3, -2), (-2, -2, -2), (-2, -2, -2, -2, -2, -2)])

    def test_index_change_on_ten_cell_cores(self):
        report = index_walk(10)
        for b, cycles in report["cycles_by_response"].items():
            for cycle in cycles:
                self.assertIn(cycle["index_change"], (-1, 0, 1))
                self.assertLessEqual(cycle["blocks"], 7)
        self.assertEqual(report["cycles_by_response"]["2"], [{"blocks": 2, "index_change": 0, "entry_residue": 4, "gate_free_moves": [-2]}])


if __name__ == "__main__":
    unittest.main()
