import json
import unittest

from exact_tails import game_depths, replay_witness
from exact_window import (
    CERTIFICATE, WINDOW, X_WINDOW, captured_closure, head_words, realizable_game_is_wider_window,
    realizable_transitions,
)
from lattice_frame import greatest_safe
from survivors import macro


class RealizableGameTest(unittest.TestCase):
    def test_realizable_successors_are_the_wider_window_images_at_window_ten(self):
        # cheap instance of the identity: realizable game on 14-cell states for window 10
        mask = (1 << 14) - 1
        for state in list(head_words(14))[:2048]:
            game = {macro(state | (free << 14)) & mask for free in range(16)}
            self.assertEqual(game, realizable_transitions(state, 10))

    def test_realizable_game_pullback_is_the_level_four_set(self):
        report = realizable_game_is_wider_window(10)
        self.assertEqual(report["state_cells"], 14)
        self.assertTrue(report["identical_transitions"])
        # at window 10 the wider game is S_14; no ten-cell word has all sixteen extensions game-safe
        safe14 = set(greatest_safe(14)[0])
        self.assertEqual([w for w in head_words(10) if all(w | (e << 10) in safe14 for e in range(16))], [])


class CapturedClosureTest(unittest.TestCase):
    def test_captured_words_are_closed_with_their_prefix_width(self):
        self.assertEqual(captured_closure(14, 16), {"14": 15, "15": 30, "16": 60})


class CertificateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.certificate = json.loads(CERTIFICATE.read_text())

    def test_partition_of_head01_words(self):
        exact = set(self.certificate["exact_words"])
        witnesses = {int(w) for w in self.certificate["witnesses"]}
        self.assertEqual(self.certificate["window"], WINDOW)
        self.assertFalse(exact & witnesses)
        self.assertEqual(exact | witnesses, set(head_words(WINDOW)))
        self.assertEqual(self.certificate["unresolved"], [])

    def test_prefix_law_reproduces_the_exact_set_at_the_x_window(self):
        exact = set(self.certificate["exact_words"])
        exact14 = set(json.loads((CERTIFICATE.parent / "exact-tail-certificate.json").read_text())["exact_words"])
        below = {w for w in head_words(X_WINDOW) if w in exact and (w | (1 << X_WINDOW)) in exact}
        self.assertEqual(below, exact14)
        self.assertEqual(len(exact14), 185)

    def test_every_witness_replays_and_rises_exactly_at_its_last_group(self):
        for word, groups in list(self.certificate["witnesses"].items())[:400]:
            self.assertEqual(replay_witness(int(word), groups, WINDOW), len(groups))

    def test_game_safe_words_are_exact_and_extras_have_positive_game_depth(self):
        safe, images, _ = greatest_safe(WINDOW)
        depths = game_depths(WINDOW, images)
        exact = set(self.certificate["exact_words"])
        self.assertLessEqual(set(safe), exact)
        for item in self.certificate["extras"]:
            self.assertGreater(depths[item["word"]], 0)
            self.assertGreaterEqual(item["level"], 1)


class CertificateSixteenTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.certificate = json.loads((CERTIFICATE.parent / "exact-window-16-certificate.json").read_text())
        cls.exact15 = set(json.loads(CERTIFICATE.read_text())["exact_words"])

    def test_partition_of_head01_words_at_sixteen(self):
        exact = set(self.certificate["exact_words"])
        witnesses = {int(w) for w in self.certificate["witnesses"]}
        self.assertEqual(self.certificate["window"], 16)
        self.assertFalse(exact & witnesses)
        self.assertEqual(exact | witnesses, set(head_words(16)))
        self.assertEqual(self.certificate["unresolved"], [])

    def test_prefix_law_reproduces_the_exact_set_at_fifteen(self):
        exact = set(self.certificate["exact_words"])
        below = {w for w in head_words(15) if w in exact and (w | (1 << 15)) in exact}
        self.assertEqual(below, self.exact15)
        self.assertEqual(len(self.exact15), 503)

    def test_levels_reach_eight_and_each_witness_replays(self):
        levels = {item["level"] for item in self.certificate["extras"]}
        self.assertEqual(max(levels), 8)
        self.assertEqual(self.certificate["top_game_window"], 24)
        for word, groups in list(self.certificate["witnesses"].items())[:300]:
            self.assertEqual(replay_witness(int(word), groups, 16), len(groups))


if __name__ == "__main__":
    unittest.main()
