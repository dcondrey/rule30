from __future__ import annotations

import unittest

from closure import avoidance_closure, verify_closure
from supports import (
    driven_supports,
    evaluate,
    finite_seed_supports,
    shift,
)
from verify import (
    avoidance_cap,
    classify,
    negative_family,
    negative_family_certificate,
    numbered_block,
)
from termination import cutoff_counterexample, quiet_reduction


def full_step(row: set[int]) -> set[int]:
    if not row:
        return set()
    return {
        i for i in range(min(row) - 1, max(row) + 2)
        if (30 >> (4 * (i - 1 in row) + 2 * (i in row) + (i + 1 in row))) & 1
    }


def driven_step(row: tuple[int, ...], wall: int) -> tuple[int, ...]:
    padded = (wall, *row, 0, 0)
    return tuple(
        (30 >> (4 * padded[i - 1] + 2 * padded[i] + padded[i + 1])) & 1
        for i in range(1, len(row) + 2)
    )


class SupportsTest(unittest.TestCase):
    def test_finite_seeds_against_numbered_rule(self) -> None:
        for encoded in range(32):
            initial = tuple((encoded >> j) & 1 for j in range(5))
            supports = finite_seed_supports(initial, 15, horizon=31)
            row = {-j for j, bit in enumerate(initial) if bit}
            for time in range(32):
                for j, support in enumerate(supports):
                    self.assertEqual(evaluate(support, time), int(time - j in row))
                row = full_step(row)

    def test_singleton_and_seed_constants(self) -> None:
        singleton = finite_seed_supports((1,), 7)
        self.assertEqual(singleton, tuple(map(frozenset, (
            {0}, {1}, {1}, {2}, {2, 3, 4}, {3, 5, 7}, {3, 5, 8},
            {4, 6, 8, 9, 12, 14, 16},
        ))))
        self.assertEqual(finite_seed_supports((1, 1), 1)[1], frozenset((0, 1)))
        self.assertEqual(finite_seed_supports((), 4), (frozenset(),) * 5)

    def test_shift_against_vandermonde_evaluation(self) -> None:
        for encoded in range(256):
            support = frozenset(j for j in range(8) if encoded >> j & 1)
            for amount in (0, 1, 2, 3, 4):
                shifted = shift(support, amount)
                for time in range(16):
                    self.assertEqual(evaluate(shifted, time), evaluate(support, time + amount))

    def test_driven_cones_and_truncation_boundaries(self) -> None:
        for drive in ((0, 0, 0, 1), (0, 1), (1,), (0, 0, 1, 1)):
            for seed in range(32):
                for horizon in (0, 1, 2, 7, 8, 9, 31, 32, 33):
                    cone = driven_supports(seed, horizon, drive)
                    row = tuple((seed >> j) & 1 for j in range(seed.bit_length()))
                    for time in range(horizon + 1):
                        for position in range(1, seed.bit_length() + time + 3):
                            actual = row[position - 1] if position <= len(row) else 0
                            self.assertEqual(cone.cell(time, position), actual)
                        row = driven_step(row, drive[time % len(drive)])

    def test_clipped_coefficients_equal_full_tail_coefficients(self) -> None:
        small = driven_supports(8, 9)
        large = driven_supports(8, 33)
        for j, support in enumerate(small.rows):
            limit = small.horizon - small.origins[j]
            self.assertEqual(support, frozenset(k for k in large.rows[j] if k <= limit))

    def test_entry_and_horizon_guard(self) -> None:
        for horizon, expected in ((7, None), (8, 8), (9, 8)):
            self.assertEqual(driven_supports(0, horizon).first_k_entry(), expected)
        with self.assertRaises(ValueError):
            driven_supports(0, 8).cell(9, 1)
        with self.assertRaises(ValueError):
            driven_supports(0, 8, (0, 1)).first_k_entry()

    def test_invalid_inputs(self) -> None:
        for value in (-1, 1.5, True):
            with self.assertRaises(ValueError):
                driven_supports(value, 0)
            with self.assertRaises(ValueError):
                driven_supports(0, value)
        for drive in ((), (0, 2), (0, 0.0)):
            with self.assertRaises(ValueError):
                driven_supports(0, 0, drive)

    def test_negative_certificate_and_unresolved_are_distinct(self) -> None:
        width, states = avoidance_cap()
        self.assertEqual((width, len(states)), (16, 15))
        for state in states:
            for exterior in range(16):
                successor, pattern = numbered_block(state, exterior, width)
                self.assertIn(successor, states)
                self.assertEqual(pattern, (0, 0, 0))
        self.assertEqual(classify(driven_supports(8, 7))["status"], "unresolved")
        result = classify(driven_supports(8, 8))
        self.assertEqual(result["status"], "never_enters_K")
        self.assertEqual(result["avoidance_certificate_time"], 8)
        self.assertEqual(classify(driven_supports(0, 8))["status"], "enters_K")

    def test_negative_relay_family_for_every_checked_exterior(self) -> None:
        cap = negative_family_certificate()
        for layers in range(5):
            width = 16 + 7 * layers
            prefix = sum(8 << (7 * k) for k in range(layers))
            states = frozenset(prefix | (state << (1 + 7 * layers)) for state in cap)
            for state in states:
                witness = negative_family(state, cap)
                self.assertIsNotNone(witness)
                self.assertEqual(witness["relay_layers"], layers)
                for exterior in range(16):
                    successor, pattern = numbered_block(state, exterior, width)
                    self.assertIn(successor, states)
                    self.assertEqual(pattern, (0, 0, 0))
            seed = prefix | (1044 << (1 + 7 * layers))
            self.assertEqual(classify(driven_supports(seed, 0))["status"], "never_enters_K")
        self.assertIsNone(negative_family(0, cap))
        self.assertIsNone(negative_family(4, cap))

    def test_D_prefix_is_not_an_avoidance_certificate(self) -> None:
        self.assertEqual(classify(driven_supports(56, 0))["status"], "unresolved")
        self.assertEqual(driven_supports(56, 4).first_k_entry(), 4)

    def test_truncated_relays_reach_negative_family_at_eight(self) -> None:
        base = driven_supports(4, 8)
        self.assertEqual(base.prefix(8, 15), 1044)
        self.assertEqual(tuple(base.cell(t, 1) for t in (0, 1, 2, 4, 5, 6)), (0, 0, 1, 0, 0, 1))
        for layers in (1, 2, 3, 4, 8):
            seed = sum(8 << (7 * k) for k in range(layers))
            result = classify(driven_supports(seed, 8))
            self.assertEqual(result["status"], "never_enters_K")
            self.assertEqual(result["relay_layers"], layers - 1)
            self.assertEqual(result["avoidance_certificate_time"], 8)

    def test_realizable_fixed_cutoff_counterexamples(self) -> None:
        for cutoff in (0, 1, 2, 7, 8, 9, 15, 16, 17):
            result = cutoff_counterexample(cutoff)
            self.assertEqual(result["new_second_projection"], [cutoff])

    def test_quiet_branch_and_regenerated_relay(self) -> None:
        result = quiet_reduction()
        self.assertEqual(result["relay_depths"], [0, 1, 0, 0])
        self.assertEqual(classify(driven_supports(552, 8))["status"], "unresolved")
        self.assertEqual(classify(driven_supports(552, 12))["status"], "never_enters_K")

    def test_independent_closed_prefix_certificate_and_state_budgets(self) -> None:
        for budget, expected in ((14, "state_budget"), (15, "certified_avoidance"),
                                 (16, "certified_avoidance")):
            result = avoidance_closure(2088, 16, budget)
            self.assertEqual(result.status, expected)
            if result.status == "certified_avoidance":
                verify_closure(result)
                self.assertEqual(len(result.states), 15)
        escape = avoidance_closure(8, 4, 16)
        self.assertEqual(escape.status, "abstract_escape")
        for source, exterior, target in escape.escape_path:
            self.assertEqual(numbered_block(source, exterior, 4)[0], target)
        self.assertEqual(classify(driven_supports(8, 8))["status"], "never_enters_K")
        with self.assertRaises(ValueError):
            verify_closure(escape)

    def test_invalid_closure_parameters(self) -> None:
        for args in ((0, 3, 1), (16, 4, 1), (0, 4, 0), (-1, 4, 1)):
            with self.assertRaises(ValueError):
                avoidance_closure(*args)


if __name__ == "__main__":
    unittest.main()
