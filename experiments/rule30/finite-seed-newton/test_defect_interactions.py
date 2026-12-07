from __future__ import annotations

import unittest
from dataclasses import asdict
import json

from check_defect_interactions import verify_capture
from defect_interactions import capture, first_difference, pair_seed
from defect_rank import assemble, normalize
from verify import numbered_rows
from zero_suffix import cap_prefix_width, finite_predecessor


class DefectInteractionTest(unittest.TestCase):
    def test_interacting_quiet_packets_exceed_the_sum_of_isolated_lifetimes(self) -> None:
        self.assertEqual(pair_seed(100, 31, 0, 0), 3814)
        self.assertEqual([capture(seed, 30).block for seed in (3814, 358, 3714)], [17, 5, 4])
        for seed, stop in ((3814, 17), (358, 5), (3714, 4)):
            for time, row in enumerate(numbered_rows(seed, 4 * stop, (0, 0, 1, 1))):
                if time % 4:
                    continue
                packed = sum(bit << position for position, bit in enumerate(row))
                self.assertEqual(packed & 3, 2)
                self.assertEqual(cap_prefix_width(packed) is not None, time == 4 * stop)

    def test_independent_checker_rejects_changed_front_debt_and_stop(self) -> None:
        claimed = json.loads(json.dumps(asdict(capture(3814, 30))))
        verify_capture(3814, claimed, 30)
        for field, value in (("minimum_front", -4), ("minimum_debt", -1),
                             ("block", 16), ("final_core", 522),
                             ("first_reuse", [0, 0, 2]), ("first_crossing", [0, 2, 1, 3])):
            with self.assertRaises(AssertionError):
                verify_capture(3814, {**claimed, field: value}, 30)

    def test_capture_summary_against_complete_numbered_zero_suffix_histories(self) -> None:
        for core in (0, 34, 138, 74890, 118005, pair_seed(4, 37, 1, 1)):
            result = capture(core, 500)
            self.assertIsNotNone(result.block)
            layers = 1 - result.minimum_debt
            _, core = normalize(core)
            seed = assemble(layers, core)
            previous = None
            minimum_front = first_difference(core)
            for time, row in enumerate(numbered_rows(seed, 4 * result.block, (0, 0, 1, 1))):
                packed = sum(bit << position for position, bit in enumerate(row))
                if previous is not None:
                    self.assertEqual(finite_predecessor(packed, (0, 0, 1, 1)[(time - 1) % 4]),
                                     previous)
                previous = packed
                if time % 4:
                    continue
                counter, current = normalize(packed)
                debt = counter - layers
                minimum_front = min(minimum_front, 7 * debt + first_difference(current))
                self.assertEqual(cap_prefix_width(current) is not None, time == 4 * result.block)
            self.assertEqual(current, result.final_core)
            self.assertEqual(debt, result.final_debt)
            self.assertEqual(minimum_front, result.minimum_front)

    def test_packet_construction_retains_the_zero_exterior_and_exact_gap(self) -> None:
        for gap in (0, 1, 2, 32):
            for buffer in (0, 1, 4):
                row = pair_seed(4, 37, gap, buffer)
                self.assertEqual((row ^ assemble(gap + buffer + 2, 0)),
                                 4 | (37 << (7 * (gap + 1))))
                self.assertEqual(row >> (7 * (gap + buffer + 2)), 0)
                self.assertEqual(row & 3, 2)
                self.assertNotEqual(row & 127, 2)

    def test_budget_is_an_unresolved_outcome_including_its_boundary(self) -> None:
        result = capture(0, 2)
        self.assertEqual(result.block, 2)
        self.assertIsNone(capture(0, 1).block)
        self.assertEqual(capture(0, 3), result)
        self.assertEqual(capture(522, 0).block, 0)
        self.assertIsNone(capture(0, 0).block)
        for value in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                capture(value, 5)
            with self.assertRaises(ValueError):
                capture(0, value)
        for packet in (0, 128, True):
            with self.assertRaises(ValueError):
                pair_seed(packet, 1, 0, 0)
        with self.assertRaises(ValueError):
            pair_seed(1, 1, -1, 0)
        with self.assertRaises(ValueError):
            first_difference(2)


if __name__ == "__main__":
    unittest.main()
