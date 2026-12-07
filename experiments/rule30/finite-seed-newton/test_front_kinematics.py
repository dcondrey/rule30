import unittest

from exact_tails import FRONT_TABLE
from front_kinematics import (
    block_moves,
    BOUNCE_PAIRS, NET_RETREAT_GATES, advance_free_runs, displacement, first_gap, scan_displacement,
    x_cycle_fronts,
)
from lattice_frame import lattice


class RetreatClassTest(unittest.TestCase):
    def test_bounce_pairs_retreat_by_exactly_one_cell_and_advance_next(self):
        for phase, residue in BOUNCE_PAIRS:
            for pattern in range(0, 256, 1):
                right = lattice(residue + 1, phase) ^ (pattern & 1)
                self.assertEqual(displacement(phase, residue, pattern, 8), 1 if right else 0)
            self.assertEqual(FRONT_TABLE[(phase + 1) % 4][(residue + 1) % 7], "advance")

    def test_net_retreat_gates_need_differences_beside_the_front(self):
        for (phase, residue), required in NET_RETREAT_GATES.items():
            for pattern in range(256):
                bits = tuple((pattern >> i) & 1 for i in range(len(required)))
                disp = displacement(phase, residue, pattern, 8)
                if bits == required:
                    self.assertGreaterEqual(disp, 2)
                else:
                    self.assertIn(disp, (0, 1))

    def test_no_other_pair_moves_the_front_right_by_two(self):
        for phase in range(4):
            for residue in range(7):
                if (phase, residue) in NET_RETREAT_GATES:
                    continue
                for pattern in range(256):
                    self.assertLessEqual(displacement(phase, residue, pattern, 8), 1)

    def test_scan_formula_and_landing_bound(self):
        for phase in range(4):
            for residue in range(7):
                for pattern in range(1 << 8):
                    disp = displacement(phase, residue, pattern, 8)
                    self.assertEqual(disp, scan_displacement(phase, residue, pattern, 8))
                    gap = first_gap(pattern, 8)
                    if gap is not None:
                        self.assertLessEqual(disp, gap)

    def test_unconditional_retreat_lands_one_cell_unless_two_differences(self):
        # (3,1): x_{F+1} = 1 bounces; x_{F+1} = 0 with x_{F+2} = 1 bounces; both zero is a net retreat
        self.assertEqual(lattice(2, 3), 1)
        self.assertEqual(lattice(3, 3), 1)
        for pattern in range(256):
            d1, d2 = pattern & 1, (pattern >> 1) & 1
            disp = displacement(3, 1, pattern, 8)
            if d1 == 0:
                self.assertEqual(disp, 1)
            elif d2 == 0:
                self.assertEqual(disp, 1)
            else:
                self.assertGreaterEqual(disp, 2)


class XCycleTest(unittest.TestCase):
    def test_protected_classes_have_fixed_front_trajectories(self):
        report = x_cycle_fronts()
        self.assertEqual(report["trajectories_by_class"], {"522": [[4, 3, 6, 5, 6]], "674": [[6, 5, 4, 3, 4]]})
        self.assertEqual(report["x_states"], 15)


class BlockMoveTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = block_moves(8)

    def test_gate_free_blocks_advance_two_cells_and_walk_to_residue_four(self):
        table = self.report["block_displacement_by_phase_zero_residue"]
        for residue in ("0", "1", "5", "6"):
            self.assertEqual(table[residue], {"no gate": [-2]})
        self.assertEqual(table["2"], {"no gate": [-3, -2]})
        self.assertEqual(table["3"]["no gate"], [-2])
        self.assertNotIn("no gate", table["4"])
        self.assertEqual(self.report["gate_free_residue_walk"], {"0": [5], "1": [6], "2": [0, 6], "3": [1], "4": [],
                                                                "5": [3], "6": [4]})
        self.assertEqual(max(self.report["gate_free_blocks_before_forced_gate"].values()), 6)

    def test_residue_four_response_is_short_beside_a_difference(self):
        table = self.report["block_displacement_by_phase_zero_residue"]["4"]
        for bits in ("d01", "d10", "d11"):
            self.assertLessEqual(max(table["gate " + bits]), 2)
            self.assertGreaterEqual(min(table["gate " + bits]), 1)
        self.assertEqual(min(table["gate d00"]), 2)
        self.assertGreaterEqual(max(table["gate d00"]), 3)
        self.assertNotIn(4, table["gate d00"])

    def test_residue_three_gate_needs_two_agreeing_cells(self):
        table = self.report["block_displacement_by_phase_zero_residue"]["3"]
        self.assertEqual(set(table), {"no gate", "gate d00"})
        self.assertGreaterEqual(min(table["gate d00"]), 2)


class AdvanceFreeRunTest(unittest.TestCase):
    def test_advance_forced_without_net_retreat(self):
        report = advance_free_runs()
        self.assertEqual(report["advance_free_cycles"], 0)
        self.assertLess(report["maximum"], 12)
        self.assertEqual(report["microsteps_to_forced_advance_by_state"]["0,2"], 1)


if __name__ == "__main__":
    unittest.main()
