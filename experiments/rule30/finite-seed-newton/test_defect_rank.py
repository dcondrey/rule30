from __future__ import annotations

from collections import defaultdict
import unittest

from defect_rank import (
    advance, assemble, bounded_core_ranks, clock_escape, inverse_prefix,
    normalize, verify_clock_witness, verify_core_ranks, verify_profile_collision,
)
from quiet_returns import first_return
from supports import driven_supports
from verify import numbered_block, numbered_rows


class DefectRankTest(unittest.TestCase):
    def test_normalization_and_advance_against_numbered_rule(self) -> None:
        for seed in range(512):
            normalized = normalize(seed)
            self.assertEqual(assemble(*normalized), seed)
            final = list(numbered_rows(seed, 4, (0, 0, 1, 1)))[-1]
            packed = sum(bit << i for i, bit in enumerate(final))
            self.assertEqual(assemble(*advance(*normalized)), packed)
        for layers in (1, 2, 5):
            for core in (0, 1, 16, 127, 128, 138, 570):
                self.assertEqual(normalize(assemble(layers, core)), (layers, core))
                expected_width = 7 * layers + (core.bit_length() if core else -5)
                self.assertEqual(assemble(layers, core).bit_length(), expected_width)
        with self.assertRaises(ValueError):
            assemble(0, 2)
        with self.assertRaises(ValueError):
            advance(0, 2)

    def test_inverse_prefix_completeness_at_all_seven_bit_targets(self) -> None:
        expected = defaultdict(list)
        for source in range(1 << 11):
            target, _ = numbered_block(source & 127, source >> 7, 7, (0, 0, 1, 1))
            expected[target].append(source)
        for target in range(128):
            self.assertEqual(inverse_prefix(target, 7), tuple(expected[target]))
        with self.assertRaises(ValueError):
            inverse_prefix(0, 3)
        with self.assertRaises(ValueError):
            inverse_prefix(128, 7)

    def test_bounded_core_certificate_rejects_mutation_or_missing_state(self) -> None:
        rank = bounded_core_ranks(8)
        self.assertEqual(verify_core_ranks(8, rank)["maximum_rank"], 2)
        damaged = dict(rank)
        damaged[0] = 0
        with self.assertRaises(AssertionError):
            verify_core_ranks(8, damaged)
        missing = dict(rank)
        del missing[0]
        with self.assertRaises(AssertionError):
            verify_core_ranks(8, missing)
        for width in (-1, 15, True):
            with self.assertRaises(ValueError):
                bounded_core_ranks(width)

    def test_seed_bits_change_escape_despite_equal_width_and_period(self) -> None:
        first = verify_clock_witness(clock_escape(assemble(3, 32), 8))
        second = verify_clock_witness(clock_escape(assemble(3, 33), 8))
        self.assertEqual(first["initial_width"], second["initial_width"])
        self.assertEqual(first["period_blocks"], second["period_blocks"])
        self.assertNotEqual(first["sampled_support"], second["sampled_support"])
        self.assertEqual((first["witness_block"], second["witness_block"]), (2, 1))

    def test_clock_escape_at_physical_width_boundary(self) -> None:
        self.assertGreater(verify_clock_witness(clock_escape(8, 3))["witness_core_width"], 3)
        for limit in (4, 5):
            with self.assertRaises(ValueError):
                clock_escape(8, limit)
        for limit in range(6):
            for seed in range(1 << limit, 1 << (limit + 1)):
                result = clock_escape(seed, limit)
                self.assertLessEqual(result["witness_block"], result["period_blocks"] + 5)
                verify_clock_witness(result)

    def test_moving_profile_collision_in_seeded_newton_supports(self) -> None:
        result = verify_profile_collision()
        self.assertEqual(result["consecutive_uncaptured_clean_returns"], 15)
        cone = driven_supports(4454, 92, (0, 0, 1, 1))
        first = normalize(cone.prefix(8, 21))
        later = normalize(cone.prefix(68, 81))
        self.assertEqual((first[0], first[1] & 16383), (later[0], later[1] & 16383))
        self.assertNotEqual(first[1], later[1])
        self.assertEqual(cone.prefix(92, 14), 4618)

    def test_two_regenerated_relays_on_a_clean_return(self) -> None:
        seed = 9585922
        kind, blocks, row = first_return(seed)
        self.assertEqual((kind, blocks), ("clean_return", 1))
        self.assertEqual(normalize(seed), (1, 74890))
        self.assertEqual(normalize(row), (3, 76))


if __name__ == "__main__":
    unittest.main()
