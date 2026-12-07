from __future__ import annotations

from dataclasses import replace
import json
import unittest

from survivors import cap_language, macro, word
from verify import numbered_rows
from zero_suffix import (
    HERE, Stop, build_tree, cap_prefix_width, children, finite_predecessor,
    finite_predecessor_with_wall,
    inverse_history, stopping_witness, survivor_seed, verify_inverse, verify_tree,
)


class ZeroSuffixTest(unittest.TestCase):
    def test_finite_output_forces_both_the_input_and_its_wall(self) -> None:
        images = {}
        for seed in range(512):
            for wall in (0, 1):
                final = list(numbered_rows(seed, 1, (wall,)))[-1]
                packed = sum(bit << position for position, bit in enumerate(final))
                self.assertNotIn(packed, images)
                images[packed] = seed, wall
        self.assertEqual(set(images), set(range(1024)))
        for row, pair in images.items():
            self.assertEqual(finite_predecessor_with_wall(row), pair)
        self.assertEqual(finite_predecessor_with_wall(0), (0, 0))
        self.assertEqual(finite_predecessor_with_wall(1), (0, 1))
        for value in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                finite_predecessor_with_wall(value)

    def test_exact_inverse_including_empty_rows_and_missing_images(self) -> None:
        result = verify_inverse()
        self.assertEqual(result, {"one_step_output_rows": 2048, "complete_histories": 256})
        self.assertEqual(finite_predecessor(0, 0), 0)
        self.assertIsNone(finite_predecessor(0, 1))
        self.assertEqual(finite_predecessor(1, 1), 0)
        self.assertIsNone(finite_predecessor(1, 0))
        self.assertIsNone(inverse_history(0, 1))

    def test_inverse_arguments_and_boolean_rejection(self) -> None:
        for value in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                finite_predecessor(value, 0)
            with self.assertRaises(ValueError):
                inverse_history(2, value)
        for wall in (-1, 2, True):
            with self.assertRaises(ValueError):
                finite_predecessor(2, wall)
        with self.assertRaises(ValueError):
            cap_prefix_width(-1)

    def test_cap_recognizer_retains_short_seed_guards_and_relay_layers(self) -> None:
        capture = cap_language()
        for seed in range(8192):
            self.assertEqual(cap_prefix_width(seed) is not None, capture.accepts(word(seed)))
        self.assertEqual(cap_prefix_width(522), 14)
        self.assertEqual(cap_prefix_width(2 | (522 << 7)), 21)
        self.assertIsNone(cap_prefix_width(522 | (1 << 13)))

    def test_survival_is_pulled_back_to_the_actual_initial_seed(self) -> None:
        cases = ((2, 1, True), (2, 2, False), (130, 15, True), (130, 16, False),
                 (16642, 28, True), (16642, 29, False), (2130178, 39, True),
                 (2130178, 40, False))
        for seed, blocks, survives in cases:
            row = seed
            for _ in range(blocks):
                row = macro(row)
            self.assertEqual(survivor_seed(row, blocks), seed if survives else None)

    def test_stop_budget_is_an_unfinished_search(self) -> None:
        for seed, stop in ((2, 2), (130, 16)):
            with self.assertRaises(RuntimeError):
                stopping_witness(seed, stop - 1)
            self.assertEqual(stopping_witness(seed, stop).block, stop)
            self.assertEqual(stopping_witness(seed, stop + 1).block, stop)
        for value in (0, -1, True):
            with self.assertRaises(ValueError):
                build_tree(value)
        with self.assertRaises(ValueError):
            stopping_witness(1)
        with self.assertRaises(ValueError):
            build_tree(1, True)

    def test_initial_bit_cone_boundary(self) -> None:
        witness = stopping_witness(2)
        self.assertEqual(witness, Stop(2, "cap", 2, 14))
        self.assertEqual(witness.cone_width, 22)
        self.assertEqual(len(children(witness)), 20)
        for position in (21, 22):
            seed = 2 | (1 << (position - 1))
            self.assertIn(seed, children(witness))
            self.assertGreater(stopping_witness(seed).block, 2)
        outside = 2 | (1 << 22)
        self.assertNotIn(outside, children(witness))
        self.assertEqual(stopping_witness(outside).block, 2)

    def test_stopping_prefix_persists_under_arbitrary_remote_extensions(self) -> None:
        for seed in (2, 34, 130, 16642):
            witness = stopping_witness(seed)
            width = max(seed.bit_length(), witness.cone_width)
            original = list(numbered_rows(seed, 4 * witness.block, (0, 0, 1, 1)))[-1]
            original += (0,) * max(0, witness.prefix_width - len(original))
            for remote in (1, 3, 14, 127):
                extended = seed | (remote << width)
                final = list(numbered_rows(extended, 4 * witness.block, (0, 0, 1, 1)))[-1]
                self.assertEqual(final[:witness.prefix_width], original[:witness.prefix_width])
                self.assertLessEqual(stopping_witness(extended, witness.block).block, witness.block)

    def test_exact_branch_completeness_and_changed_witness_rejection(self) -> None:
        tree = build_tree(2)
        summaries = verify_tree(tree)
        self.assertEqual([row["nodes"] for row in summaries], [1, 20])
        self.assertEqual([row["maximum_first_stop_block"] for row in summaries], [2, 16])
        invalid = (
            (tree[0], tree[1][:-1]),
            (tree[0], tree[1] + (tree[1][0],)),
            ((replace(tree[0][0], block=1),), tree[1]),
            ((replace(tree[0][0], prefix_width=13),), tree[1]),
            ((replace(tree[0][0], kind="rise"),), tree[1]),
        )
        for changed in invalid:
            with self.assertRaises(AssertionError):
                verify_tree(changed)

    def test_saved_certificate_is_the_complete_four_level_tree(self) -> None:
        certificate = json.loads((HERE / "initial-bit-certificate.json").read_text())
        self.assertEqual(certificate["drive"], [0, 0, 1, 1])
        tree = tuple(tuple(Stop(**{**witness, "seed": int(witness["seed"])})
                           for witness in level) for level in certificate["levels"])
        self.assertEqual(tree, build_tree(4))
        self.assertEqual([max(witness.block for witness in level) for level in tree],
                         [2, 16, 29, 40])


if __name__ == "__main__":
    unittest.main()
