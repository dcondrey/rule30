import json
import unittest

from exact_tails import (
    CERTIFICATE, FRONT_TABLE, WINDOW, alternating_word_images, always_stay, empty_safe_sets, every_block_moves,
    exact_chain, exterior_image_sizes, front_moves, game_depths, parse_output, pullback, reachable_window_gap,
    replay_witness,
)
from lattice_frame import front_step, greatest_safe, lattice, rule30


class FrontMoveTest(unittest.TestCase):
    def test_table_matches_front_rule(self):
        report = front_moves()
        self.assertEqual(report["decisions"], [(1, 2), (1, 3), (2, 1), (3, 0), (3, 3), (3, 4), (3, 5), (3, 6)])
        self.assertEqual(report["unconditional_retreat"], [(3, 1)])
        self.assertNotIn("decision", FRONT_TABLE[0])

    def test_decision_is_resolved_by_the_right_neighbour_with_numbered_gates(self):
        # residue 3 at phase 1: x_{F+1} = 0 keeps the front, x_{F+1} = 1 sends it beyond F
        for right, expected in ((0, "stays"), (1, "retreats")):
            site = 21 + 3
            row = [lattice(i, 1) for i in range(40)]
            row[site] ^= 1
            row[site + 1] = right
            nxt = [rule30(row[i - 1], row[i], row[i + 1]) for i in range(1, 39)]
            front = next(i for i in range(1, 38) if nxt[i - 1] != lattice(i, 2))
            self.assertEqual(front == site, expected == "stays")
            self.assertEqual(front > site, expected == "retreats")
            self.assertEqual(front_step(3, 1, right), (False, right == 0))

    def test_every_block_moves_and_always_stay_rate(self):
        self.assertTrue(every_block_moves(FRONT_TABLE))
        self.assertEqual(always_stay(FRONT_TABLE), {"microsteps": 12, "cells": 7, "decisions": 3})


class SafeSetTest(unittest.TestCase):
    def test_no_tail_independent_word_below_the_X_window(self):
        self.assertEqual(empty_safe_sets(11, 13), {"11": 0, "12": 0, "13": 0})
        self.assertEqual(len(greatest_safe(WINDOW)[0]), 171)

    def test_game_depth_never_iff_game_safe(self):
        safe, images, _ = greatest_safe(WINDOW)
        depths = game_depths(WINDOW, images)
        self.assertEqual({w for w in range(2, 1 << WINDOW, 4) if depths[w] < 0}, set(safe))
        self.assertEqual(depths[1], 0)
        self.assertEqual(max(depths), 15)

    def test_next_exterior_is_never_a_bijection_of_the_new_cells(self):
        sizes = exterior_image_sizes()
        self.assertEqual(sizes, {"1": 32, "2": 120, "3": 72, "4": 22, "5": 4, "6": 6})
        self.assertEqual(sum(sizes.values()), 256)

    def test_game_reaches_windows_no_tail_reaches_but_not_in_one_block(self):
        self.assertEqual(reachable_window_gap(10, 1), 0)
        self.assertGreater(reachable_window_gap(10, 2), 0)

    def test_alternating_word_enters_the_protected_cycle(self):
        self.assertEqual(alternating_word_images(), {"word": 682, "images": [674]})

    def test_game_is_not_exact_at_the_X_window(self):
        safe14 = set(greatest_safe(WINDOW)[0])
        safe15 = set(greatest_safe(WINDOW + 1)[0])
        extras = pullback(WINDOW, safe15, 1) - safe14
        self.assertEqual(len(extras), 10)
        self.assertIn(426, extras)  # 01010101100000
        for word in extras:
            self.assertIn(word, safe15)
            self.assertIn(word | (1 << WINDOW), safe15)
            self.assertNotIn(word, safe14)


class WitnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.certificate = json.loads(CERTIFICATE.read_text())

    def test_partition_and_counts(self):
        exact = set(self.certificate["exact_words"])
        witnesses = {int(w) for w in self.certificate["witnesses"]}
        self.assertEqual(len(exact), 185)
        self.assertEqual(len(exact) + len(witnesses), 1 << (WINDOW - 2))
        self.assertFalse(exact & witnesses)
        self.assertIn(258, witnesses)  # the lattice prefix itself is not tail-independent

    def test_witness_replays_and_corruptions_are_rejected(self):
        word, groups = 258, self.certificate["witnesses"]["258"]
        self.assertEqual(replay_witness(word, groups), len(groups))
        with self.assertRaises(ValueError):
            replay_witness(word, groups[:-1])
        with self.assertRaises(ValueError):
            replay_witness(word, [])
        with self.assertRaises(ValueError):
            replay_witness(word, [*groups, 0])
        short = min(self.certificate["witnesses"].items(), key=lambda item: len(item[1]))
        self.assertEqual(replay_witness(int(short[0]), short[1]), len(short[1]))

    def test_exact_chain_ends_at_the_alternating_ten_cell_word(self):
        chain = exact_chain(set(self.certificate["exact_words"]))
        self.assertEqual(chain["sizes"], {"14": 185, "13": 65, "12": 17, "11": 6, "10": 1, "9": 0})
        self.assertEqual(chain["members"]["10"], [682])  # 0101010101
        self.assertEqual(format(682, "010b")[::-1], "0101010101")
        # the prefix law is sound: both extensions of 682 by four cells are exact words
        for tail in range(16):
            self.assertIn(682 | (tail << 10), self.certificate["exact_words"])
        self.assertEqual(exact_chain({2 | (1 << 13), 2})["sizes"], {"14": 2, "13": 1, "12": 0})
        self.assertEqual(exact_chain({2 | (1 << 13), 6})["sizes"], {"14": 2, "13": 0})

    def test_exact_words_have_no_rise_for_random_tails(self):
        import random

        rng = random.Random(7)
        for word in rng.sample(self.certificate["exact_words"], 12):
            for _ in range(20):
                groups = [rng.randrange(16) for _ in range(12)]
                with self.assertRaises(ValueError):
                    replay_witness(word, groups)

    def test_parse_output_rejects_inconsistent_lines(self):
        witnesses, failed = parse_output("2 2 1 8\n6 FAIL\n")
        self.assertEqual((witnesses, failed), ({2: [1, 8]}, [6]))
        with self.assertRaises(AssertionError):
            parse_output("2 3 1 8\n")


if __name__ == "__main__":
    unittest.main()
