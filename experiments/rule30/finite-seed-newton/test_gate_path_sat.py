import unittest

import descent_game as dg
import gate_path_sat as gps


class EncodingTests(unittest.TestCase):
    def test_depth_one_matches_the_transfer_relation(self):
        report = gps.agrees_with_transfer()
        self.assertTrue(report["agrees"])
        self.assertEqual(report["outcome_rows"], 139)

    def test_depth_two_matches_the_prefix_refinement_after_a_fall(self):
        report = gps.agrees_with_refinement(2, 40, dg.FALL_STATES, first_fall=True)
        self.assertEqual({s: r["paths"] for s, r in report.items()}, {"4:0011": 3, "4:0001": 2})

    def test_known_tail_reproduces_a_model(self):
        """A model's tail, replayed with every cell known in the three-valued engine, follows the path."""
        leaves, enc = gps.enumerate_paths(4, (0, 0, 1, 1), 2, first_fall=True)
        enc.solver.delete()
        for leaf in leaves:
            r = gps.cycle_repeats(4, (0, 0, 1, 1), leaf, 1, shift=0)
            self.assertTrue(r["realized"])
            bits = tuple(int(c) for c in r["tail"].replace(".", "0"))
            again = dg.run_path(dg.geometry(2, len(bits)), 4, bits, 2, tail_known=True)
            self.assertEqual([g.state for g in again.gates], [g.state for g in leaf.gates])
            self.assertEqual(list(again.gates[0].walk), list(leaf.gates[0].walk))


class DescentTests(unittest.TestCase):
    def test_second_fall_needs_four_gates(self):
        for word, within in (((0, 0, 1, 1), 20), ((0, 0, 0, 1), 20)):
            probe = gps.lowest_index_within(4, word, 12)
            self.assertFalse(probe["drops"][2]["reached"])
            probe = gps.lowest_index_within(4, word, within)
            self.assertTrue(probe["drops"][2]["reached"])

    def test_no_glider_of_spatial_period_seven(self):
        """No tail that is seven-periodic beyond eight cells is periodic in the frame moving seven cells
        left every eleven blocks."""
        self.assertFalse(gps.glider(11, -7, 7, 8)["realized"])

    def test_three_gate_cycle_closes_on_0011_itself(self):
        leaves, enc = gps.enumerate_paths(4, (0, 0, 1, 1), 3, first_fall=True)
        enc.solver.delete()
        cycle = [l for l in leaves if not l.captured and l.gates[-1].site == -7
                 and [g.state for g in l.gates] == ["4:0010", "4:0001", "4:0011"]]
        self.assertEqual(len(cycle), 1)
        self.assertTrue(gps.cycle_repeats(4, (0, 0, 1, 1), cycle[0], 1, core_width=4)["realized"])
        self.assertFalse(gps.cycle_repeats(4, (0, 0, 1, 1), cycle[0], 2, core_width=9)["realized"])
        self.assertTrue(gps.cycle_repeats(4, (0, 0, 1, 1), cycle[0], 2, core_width=10)["realized"])


if __name__ == "__main__":
    unittest.main()
