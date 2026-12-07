import unittest

from defect_rank import assemble
from early_relay_witnesses import audit
from unit_deletion_signature import independent
from zero_suffix import cap_states


class EarlyRelayWitnessesTest(unittest.TestCase):
    def test_the_two_hole_shapes_classify_the_first_three_moves(self):
        for case in audit()["cases"]:
            self.assertEqual(case["changes"], [-1, 0, 0])
            self.assertEqual(case["unit_read_guard"], 19)

    def test_peeling_a_positive_buffer_deletes_exactly_one_graph_column(self):
        for peeled in (assemble(2, 9), 4454):
            original = 2 + 128 * peeled
            before, after = independent(original, 22), independent(peeled, 22)
            self.assertTrue(all(debt > 0 for debt, _ in before))
            self.assertEqual(before, tuple((debt + 1, core) for debt, core in after))
            self.assertTrue(all(debt >= 0 and core & 16383 not in cap_states()
                                for debt, core in after))
            units = [k for k in range(22) if after[k + 1][0] - after[k][0] == 1]
            self.assertEqual(units, [6, 21] if peeled != 4454 else [0, 5, 20])
            for bit in range(peeled.bit_length()):
                if not (peeled >> bit & 1):
                    continue
                probe0 = independent(peeled ^ (1 << bit), 22)
                probe1 = independent(original ^ (1 << (bit + 7)), 22)
                self.assertEqual(probe1, tuple((debt + 1, core) for debt, core in probe0))
                self.assertEqual([probe0[k + 1][0] - probe0[k][0] != 1 for k in units],
                                 [probe1[k + 1][0] - probe1[k][0] != 1 for k in units])


if __name__ == "__main__":
    unittest.main()
