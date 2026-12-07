from __future__ import annotations

from dataclasses import replace
import json
import unittest

from branch_induction import (
    BranchStop, HERE, branch_data, build_tree, children, exit_prefix_width,
    stopping_witness, verify_tree,
)
from survivors import macro
from verify import numbered_rows


class BranchInductionTest(unittest.TestCase):
    def test_exit_prefix_is_the_shortest_explicit_guard_exclusion(self) -> None:
        for label in ("a", "c"):
            guard, _, _ = branch_data(label)
            for row in range(32):
                width = exit_prefix_width(row, label)
                self.assertEqual(width is None, row in guard)
                if width is None:
                    continue
                mask = (1 << width) - 1
                self.assertTrue(all(row & mask != head & mask for head in guard))
                if width > 1:
                    smaller = (1 << (width - 1)) - 1
                    self.assertTrue(any(row & smaller == head & smaller for head in guard))
                for remote in (1, 85, (1 << 127) | 3):
                    self.assertEqual(exit_prefix_width(row | (remote << 5), label), width)

    def test_exact_roots_and_complete_next_initial_bit_choices(self) -> None:
        self.assertEqual(branch_data("a")[2], (15, 23))
        self.assertEqual(branch_data("c")[2], (2,))
        for label, first_ones in (("a", 4), ("c", 1)):
            guard, _, roots = branch_data(label)
            for seed in range(1 << 12):
                if seed & 31 in guard:
                    low = seed
                    for _ in range(seed.bit_count() - first_ones):
                        low ^= 1 << (low.bit_length() - 1)
                    self.assertIn(low, roots)
            tree = build_tree(label, first_ones + 1)
            summaries = verify_tree(label, tree)
            self.assertEqual([row["nodes"] for row in summaries],
                             [2, 27] if label == "a" else [1, 46])

    def test_zero_suffix_cone_boundary_and_remote_initial_bits(self) -> None:
        witness = stopping_witness(2, "c")
        self.assertEqual(witness, BranchStop(2, 4, 1))
        self.assertEqual(witness.cone_width("c"), 49)
        self.assertNotIn(6, children(witness, "c"))
        for position in (48, 49, 50):
            seed = 2 | (1 << (position - 1))
            self.assertEqual(seed in children(witness, "c"), position <= 49)
        for label, seed in (("a", 15), ("a", 4111), ("c", 2), ("c", 4114)):
            witness = stopping_witness(seed, label)
            _, drive, _ = branch_data(label)
            horizon = len(drive) * witness.returns
            oracle = list(numbered_rows(seed, horizon, drive))[-1][:witness.prefix_width]
            width = max(seed.bit_length(), witness.cone_width(label))
            for remote in (1, 3, 85, (1 << 63) | 1):
                extended = seed | (remote << width)
                final = list(numbered_rows(extended, horizon, drive))[-1]
                self.assertEqual(final[:witness.prefix_width], oracle)
                self.assertLessEqual(stopping_witness(extended, label, witness.returns).returns,
                                     witness.returns)

    def test_first_exit_boundaries_and_unfinished_search(self) -> None:
        for label, seed, stop in (("a", 15, 2), ("a", 4111, 6),
                                  ("c", 2, 4), ("c", 130, 5)):
            with self.assertRaises(RuntimeError):
                stopping_witness(seed, label, stop - 1)
            for limit in (stop, stop + 1):
                self.assertEqual(stopping_witness(seed, label, limit).returns, stop)
        for label in ("", "b", None):
            with self.assertRaises(ValueError):
                branch_data(label)
        for value in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                stopping_witness(value, "c")
            with self.assertRaises(ValueError):
                stopping_witness(2, "c", value)
            with self.assertRaises(ValueError):
                build_tree("c", value)
            with self.assertRaises(ValueError):
                exit_prefix_width(value, "a")
        for label, seed in (("a", 7), ("c", 6)):
            with self.assertRaises(ValueError):
                stopping_witness(seed, label)
        with self.assertRaises(ValueError):
            build_tree("a", 3)

    def test_damaged_or_incomplete_inductions_are_rejected(self) -> None:
        for label, ones in (("a", 5), ("c", 2)):
            tree = build_tree(label, ones)
            invalid = (
                (), (tree[0], tree[1][:-1]),
                (tree[0], tree[1] + (tree[1][0],)),
                ((replace(tree[0][0], returns=1), *tree[0][1:]), tree[1]),
                ((replace(tree[0][0], prefix_width=5), *tree[0][1:]), tree[1]),
            )
            for changed in invalid:
                with self.assertRaises(AssertionError):
                    verify_tree(label, changed)

    def test_saved_complete_trees_and_sharp_all_width_bounds(self) -> None:
        certificate = json.loads((HERE / "branch-induction-certificate.json").read_text())
        expected = {"a": ([2, 27, 281], [2, 6, 9], [18, 50, 74]),
                    "c": ([1, 46, 703, 7530], [4, 5, 7, 15], [49, 61, 85, 181])}
        for label, (counts, stops, cones) in expected.items():
            saved = certificate[label]
            guard, drive, _ = branch_data(label)
            self.assertEqual(saved["drive"], list(drive))
            self.assertEqual(saved["guard"], sorted(guard))
            tree = tuple(tuple(BranchStop(**{**witness, "seed": int(witness["seed"])})
                               for witness in level) for level in saved["levels"])
            self.assertEqual(tree, build_tree(label, 6 if label == "a" else 4))
            summaries = verify_tree(label, tree)
            self.assertEqual([row["nodes"] for row in summaries], counts)
            self.assertEqual([row["maximum_first_exit_return"] for row in summaries], stops)
            self.assertEqual([row["maximum_initial_cone_width"] for row in summaries], cones)
            for summary in summaries:
                seed = summary["sharp_seed"]
                row = seed
                for _ in range(summary["maximum_first_exit_return"]):
                    self.assertIn(row & 31, guard)
                    row = macro(row, drive)
                self.assertNotIn(row & 31, guard)


if __name__ == "__main__":
    unittest.main()
