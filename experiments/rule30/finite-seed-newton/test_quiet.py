from __future__ import annotations

import json
import unittest

from quiet_returns import CLEAN_HEADS, bad_graph, first_return, ranks
from supports import driven_supports
from survivors import (
    CAP_PATH, DFA, HERE, StateBudget, cap_language, initial_survivors,
    minimize, predecessor, scanner, word,
)
from verify import numbered_rows


CAPS = frozenset(next(cap for cap in json.loads(CAP_PATH.read_text()) if cap["name"] == "X")["states"])


def captured(row: int) -> bool:
    while True:
        if row & ((1 << 14) - 1) in CAPS:
            return True
        if row & 127 != 2:
            return False
        row >>= 7


def oracle_survivor(seed: int, blocks: int) -> bool:
    if seed & 3 != 2:
        return False
    for time, row in enumerate(numbered_rows(seed, 4 * blocks, (0, 0, 1, 1))):
        if time % 4:
            continue
        encoded = sum(bit << i for i, bit in enumerate(row))
        if encoded & 1 or captured(encoded):
            return False
    return True


class QuietTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.capture, _ = minimize(cap_language())
        cls.domain, _ = minimize(initial_survivors(cls.capture))
        cls.h1, cls.h1_raw = predecessor(cls.domain, cls.domain, 10000)
        cls.h2, _ = predecessor(cls.domain, cls.h1, 20000)

    def test_capture_with_implicit_zero_suffix_and_relays(self) -> None:
        for seed in range(4096):
            self.assertEqual(self.capture.accepts(word(seed)), captured(seed))
        for layers in range(5):
            for cap in CAPS:
                seed = (cap << (7 * layers)) | sum(2 << (7 * j) for j in range(layers))
                for exterior in (0, 1, 255):
                    extended = seed | (exterior << (14 + 7 * layers))
                    self.assertTrue(self.capture.accepts(word(extended)))
        self.assertTrue(self.capture.accepts(word(522)))
        self.assertFalse(self.capture.accepts(word(2)))

    def test_scanner_against_numbered_gates_at_every_initial_length(self) -> None:
        transducer = scanner()
        self.assertEqual(len(transducer.transitions), 271)
        for length in range(11):
            for seed in range(1 << length):
                state, output = 0, []
                for i in range(length):
                    state, emitted = transducer.transitions[state][(seed >> i) & 1]
                    if emitted >= 0:
                        output.append(emitted)
                output.extend(transducer.endings[state])
                oracle = list(numbered_rows(seed, 4, (0, 0, 1, 1)))[-1]
                expected = (*oracle, *((0,) * (length + 4 - len(oracle))))
                self.assertEqual(tuple(output), expected)

    def test_predecessor_languages_against_independent_finite_rows(self) -> None:
        for horizon, dfa in enumerate((self.domain, self.h1, self.h2)):
            for seed in range(1024):
                self.assertEqual(dfa.accepts(word(seed)), oracle_survivor(seed, horizon))

    def test_saved_languages_and_global_minimum_witnesses(self) -> None:
        for horizon, width, seed in ((0, 2, 2), (1, 2, 2), (2, 6, 58), (3, 6, 58)):
            data = json.loads((HERE / f"survivor-dfa-h{horizon:02d}.json").read_text())
            dfa = DFA(tuple(tuple(pair) for pair in data["transitions"]), frozenset(data["accepting"]), data["start"])
            self.assertEqual(dfa.shortest(), word(seed))
            self.assertEqual(seed.bit_length(), width)
            self.assertTrue(oracle_survivor(seed, horizon))
            for shorter in range(1 << (width - 1)):
                self.assertFalse(oracle_survivor(shorter, horizon))
            for state, edges in enumerate(dfa.transitions):
                self.assertEqual(state in dfa.accepting, edges[0] in dfa.accepting)

    def test_state_budget_boundary_never_implies_empty_language(self) -> None:
        with self.assertRaises(StateBudget):
            predecessor(self.domain, self.domain, self.h1_raw - 1)
        for budget in (self.h1_raw, self.h1_raw + 1):
            dfa, raw = predecessor(self.domain, self.domain, budget)
            self.assertEqual(dfa, self.h1)
            self.assertEqual(raw, self.h1_raw)
            self.assertIsNotNone(dfa.shortest())

    def test_coherent_relaxation_breaks_coarse_cycles(self) -> None:
        for width in (5, 9):
            with self.assertRaises(ValueError):
                ranks(bad_graph(width))
        rank = ranks(bad_graph(13))
        self.assertEqual(len(rank), 768)
        self.assertEqual(max(rank.values()), 5)

    def test_drive_translation_in_newton_support_coordinates(self) -> None:
        for seed in (2, 14, 18, 58, 138):
            inner = driven_supports(seed, 32, (0, 0, 1, 1))
            outer = driven_supports(4 * seed, 32)
            first_rise = None
            for time in range(0, 33, 4):
                width = seed.bit_length() + time
                self.assertEqual(outer.prefix(time, width + 2), 4 * inner.prefix(time, width))
                if inner.cell(time, 1):
                    first_rise = time
                    break
                self.assertEqual(outer.prefix(time, 4), 8)
            self.assertEqual(outer.first_k_entry(), first_rise)

    def test_return_cone_ignores_bits_beyond_29_but_retains_output(self) -> None:
        for seed in (2, 10, 34, 138, 522, 2050):
            expected = first_return(seed)
            for tail in (1, 3, 31):
                extended = seed | (tail << 29)
                actual = first_return(extended)
                self.assertEqual(actual[:2], expected[:2])
                if actual[0] == "clean_return":
                    self.assertIn(actual[2] & 31, CLEAN_HEADS)
                self.assertNotEqual(actual[2], expected[2])
        with self.assertRaises(ValueError):
            first_return(58)


if __name__ == "__main__":
    unittest.main()
