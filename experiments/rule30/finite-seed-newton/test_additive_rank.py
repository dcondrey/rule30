from __future__ import annotations

from copy import deepcopy
import unittest

from additive_rank import (
    certificate, edge_block, relay_seed, reverse_bits, verify_certificate,
)
from quiet_returns import first_return
from supports import driven_supports
from survivors import cap_language, word


class AdditiveRankTest(unittest.TestCase):
    def test_independent_checker_rejects_changed_relation(self) -> None:
        saved = certificate(3)
        self.assertEqual(verify_certificate(saved)["rank"], 4)
        damaged = deepcopy(saved)
        row = damaged["relations"][0]["row"]
        key = next(iter(row))
        row[key] += 1
        with self.assertRaises(AssertionError):
            verify_certificate(damaged)

    def test_independent_checker_rejects_missing_or_duplicate_relation(self) -> None:
        saved = certificate(3)
        missing = deepcopy(saved)
        missing["relations"].pop()
        with self.assertRaises(AssertionError):
            verify_certificate(missing)
        duplicate = deepcopy(saved)
        duplicate["relations"].append(deepcopy(duplicate["relations"][0]))
        with self.assertRaises(AssertionError):
            verify_certificate(duplicate)

    def test_supported_order_boundaries(self) -> None:
        for order in (0, 9, True):
            with self.assertRaises(ValueError):
                certificate(order)
        self.assertEqual(certificate(1)["rank"], 1)
        self.assertEqual(certificate(8)["rank"], 128)

    def test_guard_boundary_preserves_two_block_capture(self) -> None:
        with self.assertRaises(ValueError):
            relay_seed(1, 255, 21)
        capture = cap_language()
        for guard in (22, 23):
            seed = relay_seed(1, 255, guard)
            cone = driven_supports(seed, 8, (0, 0, 1, 1))
            self.assertEqual(first_return(seed)[:2], ("clean_return", 1))
            for time, expected in ((0, False), (4, False), (8, True)):
                row = cone.prefix(time, seed.bit_length() + time)
                self.assertEqual(capture.accepts(word(row)), expected)
            self.assertEqual(cone.prefix(0, 7), cone.prefix(4, 7))

    def test_right_edge_permutation_matches_newton_supports(self) -> None:
        width = 8
        for context in (1, 3, 85, 255):
            seed = relay_seed(0, reverse_bits(context, width))
            cone = driven_supports(seed, 12, (0, 0, 1, 1))
            expected = context
            for time in range(0, 13, 4):
                right = seed.bit_length() + time
                actual = sum(cone.cell(time, right - i) << i for i in range(width))
                self.assertEqual(actual, expected)
                expected = edge_block(expected, width)


if __name__ == "__main__":
    unittest.main()
