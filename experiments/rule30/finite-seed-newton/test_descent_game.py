import json
from pathlib import Path
import random
import unittest

import descent_game as dg
import gate_transfer as gt


HERE = Path(__file__).resolve().parent


class EngineTests(unittest.TestCase):
    def test_copied_engine_matches_gate_transfer(self):
        report = dg.engine_agrees_with_gate_transfer(samples=300)
        self.assertTrue(report["agrees"])
        self.assertEqual(report["one_gate_leaves"], 2424)

    def test_one_gate_paths_reproduce_section_98_falls(self):
        receipt = json.loads((HERE / "gate-transfer-verification.json").read_text())
        for state, response in (("4:0011", 3), ("4:0001", 5)):
            residue, word = dg.parse_state(state)
            exact, opens = dg.refine(dg.geometry(1, 32), residue, word, 1, 32, first_fall=True)
            self.assertFalse(opens)
            recorded = {o["response"]: o["deciding_prefixes"] for o in receipt["transfer"][state]["outcomes"]
                        if o["index_change"] < 0}
            self.assertEqual(sorted(gt.word_str(b) for b, _ in exact), sorted(recorded[response]))
            self.assertTrue(all(p.gates[0].response == response and p.gates[0].index_change == -1 for _, p in exact))


class CaptureTests(unittest.TestCase):
    def test_cap_words_beside_the_front(self):
        report = dg.capture_word_lemma()
        self.assertEqual(len(report["residue_4_cap_words"]), 8)
        self.assertEqual(len(report["residue_6_cap_words"]), 7)
        self.assertTrue(all(w.startswith("000011") for w in report["residue_4_cap_words"]))

    def test_captured_leaf_is_in_the_x_cycle_with_a_known_tail(self):
        rng = random.Random(7)
        field = dg.geometry(3, 40)
        exact, _ = dg.refine(field, 4, (0, 0, 1, 1), 2, 40, first_fall=True)
        captured = [(b, p) for b, p in exact if p.captured]
        self.assertTrue(captured)
        for bits, path in captured[:20]:
            tail = tuple(rng.randrange(2) for _ in range(16))
            again = dg.run_path(field, 4, bits + tail, 3, tail_known=True)
            self.assertTrue(again.captured)
            self.assertEqual([g.state for g in again.gates], [g.state for g in path.gates])


class DescentTests(unittest.TestCase):
    def test_word_two_gates_after_a_fall(self):
        """After the 0011 fall the in-place landing from 0010 reads 0000 or 0001; after the 0001 fall it
        reads 0000: neither fall state 0011 nor 0010 recurs two gates after a fall."""
        field = dg.geometry(2, 40)
        for state, words in (("4:0011", {"4:0000", "4:0001"}), ("4:0001", {"4:0000"})):
            residue, word = dg.parse_state(state)
            exact, opens = dg.refine(field, residue, word, 2, 40, first_fall=True)
            self.assertFalse(opens)
            self.assertEqual({p.gates[1].state for _, p in exact}, words)
            self.assertTrue(all(p.gates[1].response == 2 and p.gates[1].index_change == 0 for _, p in exact))

    def test_leaves_keep_their_paths_under_random_tails(self):
        rng = random.Random(30)
        field = dg.geometry(2, 40)
        exact, _ = dg.refine(field, 4, (0, 0, 1, 1), 2, 40, first_fall=True)
        for bits, path in rng.sample(exact, 60):
            for _ in range(5):
                tail = tuple(rng.randrange(2) for _ in range(12))
                again = dg.run_path(field, 4, bits + tail, len(path.gates), tail_known=True)
                self.assertTrue(again.exact)
                if path.captured:
                    self.assertTrue(again.captured)
                self.assertEqual([(g.response, g.walk, g.state, g.site) for g in again.gates],
                                 [(g.response, g.walk, g.state, g.site) for g in path.gates])

    def test_automaton_paths_count(self):
        transfer, _ = gt.transfer_relation()
        edges = gt.gate_automaton(transfer)["edge_list"]
        self.assertEqual(len(dg.automaton_paths(edges, "4:0010", 1)), 4)
        self.assertEqual(len(dg.automaton_paths(edges, "4:0011", 2)), 11)


if __name__ == "__main__":
    unittest.main()
