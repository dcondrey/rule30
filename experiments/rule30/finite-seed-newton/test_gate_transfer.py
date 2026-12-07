import unittest

from gate_block import evolve, scan_front
from gate_transfer import (
    MAX_RESPONSE, RESIDUE_3_WORDS, RESIDUE_4_WORDS, X_LANDING, front, initial, refine, retreat_bounds, run, step,
    transfer_relation, wake_relation, word_str,
)
from lattice_frame import lattice


class EngineTest(unittest.TestCase):
    def test_known_tail_reproduces_numbered_gate_fronts(self):
        for residue in range(7):
            for pattern in range(256):
                bits = tuple((pattern >> k) & 1 for k in range(8))
                fronts, _ = evolve(residue, pattern, 8, 6)
                zero, one = initial(bits, tail_known=True)
                for t in range(1, 7):
                    zero, one = step(zero, one, (t - 1) % 4, residue)
                    self.assertEqual(front(zero, one), fronts[t] - fronts[0])

    def test_unknown_cells_stay_unknown_and_never_contradict(self):
        for residue in range(7):
            zero, one = initial((), tail_known=False)
            for t in range(1, 9):
                zero, one = step(zero, one, (t - 1) % 4, residue)
                self.assertEqual(zero & one, 0)
                # a known tail of zeros and a known tail of ones are both continuations: known cells agree
                for tail in (0, 1):
                    z, o = initial((tail,) * 30, tail_known=True)
                    for s in range(1, t + 1):
                        z, o = step(z, o, (s - 1) % 4, residue)
                    self.assertEqual(zero & ~z, 0)
                    self.assertEqual(one & ~o, 0)

    def test_exact_leaf_is_stable_under_extension(self):
        exact, opens = refine(4, (0, 0, 1, 1))
        self.assertFalse(opens)
        for bits, out in exact:
            for tail in range(8):
                again = run(4, bits + tuple((tail >> k) & 1 for k in range(3)), tail_known=True)
                self.assertTrue(again.exact)
                self.assertEqual((again.response, again.walk, again.residue, again.word),
                                 (out.response, out.walk, out.residue, out.word))


class WakeTest(unittest.TestCase):
    def test_residue_six_block_leaves_two_zeros_beside_a_residue_four_front(self):
        for pattern in range(64):
            bits = tuple((pattern >> k) & 1 for k in range(6))
            out = run(6, bits)
            self.assertTrue(out.exact)
            self.assertEqual((out.response, out.walk, out.residue, out.site), (-2, (), 4, -2))
            self.assertEqual(out.word[:2], (0, 0))

    def test_walk_through_residue_three_lands_on_0010(self):
        wake = wake_relation(max_cells=12)
        self.assertEqual(set(wake[3]["-2--2--2"]["words"]), {"0010"})
        self.assertEqual(set(wake[5]["-2--2--2--2"]["words"]), {"0010"})
        self.assertEqual(set(wake[0]["-2--2--2--2--2"]["words"]), {"0010"})
        self.assertEqual(set(wake[1]["-2--2"]["words"]), {"0000", "0010"})
        self.assertEqual(wake[0]["unrealized_walks"], ["-2--2"])
        self.assertEqual(set(wake[5]["-2"]["words"]), {"0000", "0001", "0011"})

    def test_three_one_retreat_is_at_most_nine_cells(self):
        self.assertEqual(retreat_bounds(12)["(3,1)"]["max_retreat_by_lattice"], 9)
        self.assertEqual(max(scan_front(3, 1, p, 12) for p in range(4096)), 9)
        self.assertEqual("".join(str(lattice(1 + s, 3)) for s in range(1, 11)), "1111110111")


class TransferTest(unittest.TestCase):
    def test_x_landing_words_and_0010_return_in_place_with_two_zeros(self):
        for word in RESIDUE_4_WORDS:
            if word_str(word).startswith((*X_LANDING, "0010")):
                exact, opens = refine(4, word, max_cells=16)
                self.assertFalse(opens)
                for _, out in exact:
                    self.assertEqual((out.response, out.walk, out.residue, out.site), (2, (-2,), 4, 0))
                    self.assertEqual(out.word[:2], (0, 0))

    def test_falls_end_at_0010_and_responses_are_bounded(self):
        transfer, leaves = transfer_relation()
        self.assertEqual(max(o.shape[3] - o.shape[2] for o in (o for _, o in leaves[4]) if (4 + o.shape[2]) % 7 == 1), 5)
        for state, rec in transfer.items():
            self.assertLessEqual(max(rec["responses"]), MAX_RESPONSE[rec["entry_residue"]])
            for out in rec["outcomes"]:
                self.assertGreaterEqual(out["index_change"], -1)
                if out["index_change"] < 0:
                    self.assertEqual((out["entry_residue"], out["word"]), (4, "0010"))
        self.assertEqual(transfer["4:0010"]["responses"], [2])
        self.assertEqual(transfer["4:0101"]["outcomes"][0]["word"], "0000")
        self.assertEqual(sorted(o["word"] for o in transfer["4:0001"]["outcomes"] if o["response"] == 7),
                         sorted(word_str(w) for w in RESIDUE_4_WORDS if word_str(w) != "0010"))
        self.assertEqual([s for s in transfer if 1 in transfer[s]["responses"]],
                         ["4:1010", "4:1011", "4:1100", "4:1101", "4:1110"])
        for rec in transfer.values():
            for out in rec["outcomes"]:
                if out["index_change"] == 2:
                    self.assertEqual(out["entry_residue"], 3)
                    self.assertGreaterEqual(out["response"], 13)

if __name__ == "__main__":
    unittest.main()
