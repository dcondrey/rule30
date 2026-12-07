from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from entry_returns import (
    HERE, PERIODIC_CONTROL_ROW, PERIODIC_CONTROL_WIDTH, RETURN_DRIVES,
    STABLE_THREE_BLOCK_HEADS, STABLE_TWO_BLOCK_HEADS, entry_ranks,
    finite_quiet_lift, first_return, head_graph, itinerary_ranks, open_predecessor,
    quiet_prefix_agreements, recover_wall_history,
    return_drive, return_predecessor,
    selector_graph, tail_return, verify_constant_branch_lift, verify_heads,
    verify_complete_suffix_projections, verify_periodic_control, verify_periodic_interfaces,
    verify_quiet_prefix_bounds,
    verify_return_cones, verify_selectors,
)
from history_rank import predecessor
from survivors import macro
from verify import numbered_rows
from zero_suffix import cap_prefix_width


class EntryReturnTest(unittest.TestCase):
    def test_return_time_complete_suffixes_recover_the_cut_wall(self) -> None:
        checked = verify_complete_suffix_projections()
        self.assertEqual(checked["complete_wall_histories"], 480)
        for seed, prefix, label in ((7682, 9, "a"), (4106, 11, "c")):
            drive = RETURN_DRIVES[0 if label == "a" else 2][1]
            tail = seed >> prefix
            after = macro(seed, (0, 0, 1, 1) * (len(drive) // 4))
            target = macro(tail, drive)
            for cut in (prefix - 1, prefix, prefix + 1):
                self.assertEqual(after >> cut == target, cut == prefix)
            self.assertEqual(recover_wall_history(after >> prefix, len(drive)), (tail, drive))
            for time in (0, len(drive) - 1):
                changed = (*drive[:time], 1 - drive[time], *drive[time + 1:])
                self.assertNotEqual(macro(tail, changed), target)

    def test_any_finite_wall_observation_has_a_capped_quiet_lift(self) -> None:
        for wall in ((0,), (1,), (0, 0), (1, 1, 0), RETURN_DRIVES[0][1],
                     RETURN_DRIVES[2][1] * 2):
            for tail in (0, 2, 15, (1 << 63) | 85):
                seed, prefix = finite_quiet_lift(tail, wall)
                rows = [sum(bit << position for position, bit in enumerate(row))
                        for row in numbered_rows(seed, len(wall), (0, 0, 1, 1))]
                self.assertEqual(prefix, len(wall) + 14)
                self.assertEqual(seed & 16383, 522)
                self.assertEqual(tuple((row >> (prefix - 1)) & 1 for row in rows[:-1]), wall)
                self.assertEqual(rows[-1] >> prefix, macro(tail, wall))
                self.assertTrue(all(row & 3 == 2 for row in rows[::4]))
                self.assertTrue(all(cap_prefix_width(row) == 14 for row in rows[::4]))
        for wall in ((), [0], (True,), (2,)):
            with self.assertRaises(ValueError):
                finite_quiet_lift(2, wall)
        for value in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                finite_quiet_lift(value, (0,))
            with self.assertRaises(ValueError):
                recover_wall_history(value, 1)
            with self.assertRaises(ValueError):
                recover_wall_history(2, value)
        self.assertEqual(recover_wall_history(0, 3), (0, (0, 0, 0)))
        self.assertEqual(recover_wall_history(2, 0), (2, ()))

    def test_all_head_edges_and_induction_ranks_against_numbered_rule(self) -> None:
        graph = head_graph()
        rank = entry_ranks(graph)
        self.assertEqual(verify_heads(graph, rank)["complete_four_cell_cones"], 256)
        self.assertEqual({head for head, value in rank.items() if value == 2}, {7, 11})

    def test_incomplete_edges_and_changed_ranks_are_rejected(self) -> None:
        graph = head_graph()
        rank = entry_ranks(graph)
        changed = dict(graph)
        changed[0] = frozenset()
        with self.assertRaises(AssertionError):
            verify_heads(changed, rank)
        changed_rank = dict(rank)
        changed_rank[7] = 1
        with self.assertRaises(AssertionError):
            verify_heads(graph, changed_rank)

    def test_complete_locality_cones_for_return_kind_and_time(self) -> None:
        self.assertEqual(verify_return_cones()["complete_sixteen_cell_return_cones"], 4096)
        for seed in (0, 16, 32, 48, 128, 1232, 65520):
            seed &= 511
            expected = first_return(seed)
            for tail in (1, 3, 127):
                actual = first_return(seed | (tail << 9))
                self.assertEqual(actual[:2], expected[:2])
                self.assertNotEqual(actual[2], expected[2])
        self.assertEqual([first_return(1 << (position - 1))[:2] for position in (8, 9, 10)],
                         [("entry", 2), ("zero_return", 2), ("entry", 2)])

    def test_sharp_three_block_return_retains_the_actual_row(self) -> None:
        row = 32
        heads = [row & 15]
        for _ in range(3):
            row = macro(row, (0, 0, 0, 1))
            heads.append(row & 15)
        self.assertEqual(heads, [0, 7, 10, 0])
        self.assertEqual(first_return(32), ("zero_return", 3, row))
        self.assertEqual(first_return(0)[:2], ("entry", 2))
        for row in (-1, True, 1, 15):
            with self.assertRaises(ValueError):
                first_return(row)

    def test_zero_suffix_inverse_has_no_unseen_parent(self) -> None:
        for root in (0, 16, 32):
            self.assertIsNone(return_predecessor(root))
        for seed in (16, 32, 48, 128, 1232):
            kind, blocks, after = first_return(seed)
            if kind == "zero_return":
                self.assertEqual(return_predecessor(after), seed)
                self.assertEqual(after.bit_length() - seed.bit_length(), 4 * blocks)
        for row in (-1, True, 1, 15):
            with self.assertRaises(ValueError):
                return_predecessor(row)

    def test_switched_wall_map_preserves_the_complete_returned_tail(self) -> None:
        for residue in range(32):
            for remote in (0, 1, (1 << 127) | 85):
                core = residue | (remote << 5)
                kind, blocks, after = first_return(core << 4)
                reduced = tail_return(core)
                if kind == "entry":
                    self.assertIsNone(reduced)
                    continue
                self.assertEqual(reduced, (blocks, after >> 4))
                rows = list(numbered_rows(core << 4, 4 * blocks, (0, 0, 0, 1)))
                self.assertEqual(return_drive(core), tuple(row[3] for row in rows[:-1]))
                self.assertEqual(after, 16 * sum(bit << i for i, bit in enumerate(rows[-1][4:])))
        for invalid in (-1, True, 1.0):
            with self.assertRaises(ValueError):
                tail_return(invalid)

    def test_changed_branch_drive_is_rejected_by_numbered_histories(self) -> None:
        heads, drive = RETURN_DRIVES[0]
        changed = ((heads, (1 - drive[0], *drive[1:])), *RETURN_DRIVES[1:])
        with patch("entry_returns.RETURN_DRIVES", changed):
            with self.assertRaises(AssertionError):
                verify_return_cones()

    def test_switched_wall_return_is_not_iteration_of_the_0011_map(self) -> None:
        for core in (2, 6, 7, 16):
            blocks, after = tail_return(core)
            reference = core
            for _ in range(blocks):
                reference = macro(reference)
            self.assertNotEqual(after, reference)
            fault_width = 6 if core == 16 else 7
            for width in (fault_width - 1, fault_width, fault_width + 1):
                self.assertEqual((after ^ reference) < 1 << width, width >= fault_width)

    def test_constant_return_branch_lifts_to_quiet_zero_relay_dynamics(self) -> None:
        checked = verify_constant_branch_lift()
        self.assertEqual(checked["complete_sixteen_cell_constant_branch_cones"], 128)
        for remote in (0, 1, (1 << 127) | 85):
            seed = 256 | (remote << 9)
            _, _, after = first_return(seed)
            lifted = 10 | (seed << 7)
            middle = macro(lifted)
            self.assertEqual(middle, 34 | (macro(seed, (0, 0, 0, 1)) << 7))
            self.assertEqual(macro(middle), 10 | (after << 7))
            for row in (lifted, middle):
                self.assertEqual(row & 1, 0)
                self.assertNotEqual(row & 127, 2)
                self.assertIsNone(cap_prefix_width(row))

    def test_complete_selector_cones_and_eventual_constant_wall_reduction(self) -> None:
        graph = selector_graph()
        rank = itinerary_ranks()
        checked = verify_selectors(graph, rank)
        self.assertEqual(checked["complete_selector_cones"], 22272)
        self.assertEqual(checked["maximum_wall_word_changes"], 2)
        self.assertEqual(graph[16], {0, 6, 16, 22})
        self.assertEqual(STABLE_TWO_BLOCK_HEADS, {15, 23, 31})
        self.assertEqual(STABLE_THREE_BLOCK_HEADS, {2, 10, 18, 26})
        self.assertEqual([entry["packed_columns"]
                          for entry in checked["same_branch_first_cell_columns"]],
                         [[83], [176], [422, 1446]])

    def test_incomplete_or_changed_selector_edges_and_regime_ranks_are_rejected(self) -> None:
        graph = selector_graph()
        rank = itinerary_ranks()
        missing = dict(graph)
        del missing[2]
        extra_edge = dict(graph)
        extra_edge[16] = graph[16] | {15}
        missing_edge = dict(graph)
        missing_edge[16] = graph[16] - {6}
        for changed in (missing, extra_edge, missing_edge):
            with self.assertRaises(AssertionError):
                verify_selectors(changed, rank)
        changed_rank = {**rank, 6: rank[16]}
        with self.assertRaises(AssertionError):
            verify_selectors(graph, changed_rank)

    def test_selector_cone_boundaries_and_arbitrary_remote_continuations(self) -> None:
        for core, drive in ((23, RETURN_DRIVES[0][1]), (16, RETURN_DRIVES[1][1]),
                            (25746, RETURN_DRIVES[2][1])):
            width = 5 + len(drive)
            expected = macro(core, drive) & 31
            for position in (width - 1, width, width + 1):
                after = macro(core ^ (1 << (position - 1)), drive) & 31
                self.assertEqual(after == expected, position > width)
            for remote in (1, 85, (1 << 127) | 3):
                extended = core | (remote << width)
                self.assertEqual(tail_return(extended)[1] & 31, expected)
                self.assertNotEqual(tail_return(extended)[1], tail_return(core)[1])

    def test_switch_rank_can_stay_constant_for_arbitrarily_many_returns(self) -> None:
        rank = itinerary_ranks()
        for returns in (1, 2, 17):
            width = 8 * returns + 4
            row = sum(((PERIODIC_CONTROL_ROW >> ((position + 1) % PERIODIC_CONTROL_WIDTH)) & 1)
                      << position for position in range(width))
            for _ in range(returns):
                core = row >> 4
                self.assertIn(core & 31, STABLE_TWO_BLOCK_HEADS)
                self.assertEqual(rank[core & 31], 1)
                kind, duration, row = first_return(row)
                self.assertEqual((kind, duration), ("zero_return", 2))

    def test_periodic_interfaces_have_complete_numbered_predecessor_cycles(self) -> None:
        checked = verify_periodic_interfaces()
        self.assertEqual([(row["backward_preperiod"], row["backward_cycle_length"])
                          for row in checked["interfaces"]], [(0, 80), (10, 7), (7, 60)])
        self.assertEqual(checked["numbered_rule_cells"], 1604)
        with patch("entry_returns.predecessor", return_value=(0, 0)):
            with self.assertRaises(AssertionError):
                verify_periodic_interfaces()

    def test_variable_three_block_column_is_erased_before_spatial_preperiod(self) -> None:
        wall = sum(bit << time for time, bit in enumerate(RETURN_DRIVES[2][1]))
        for repetitions in (1, 2, 5):
            repeated_wall = sum(wall << (12 * phase) for phase in range(repetitions))
            repeated_left = sum(2136 << (12 * phase) for phase in range(repetitions))
            for choices in range(1 << repetitions):
                neighbor = sum((1446 if (choices >> phase) & 1 else 422) << (12 * phase)
                               for phase in range(repetitions))
                self.assertEqual(predecessor(repeated_wall, neighbor, 12 * repetitions),
                                 (repeated_left, repeated_wall))
                mask = (1 << (12 * repetitions - 1)) - 1
                self.assertEqual(open_predecessor(repeated_wall, neighbor, 12 * repetitions),
                                 (repeated_left & mask, repeated_wall & mask))

    def test_open_temporal_inverse_against_complete_finite_histories(self) -> None:
        for seed in (0, 2, 4454, (1 << 31) | 43):
            rows = [sum(bit << position for position, bit in enumerate(row))
                    for row in numbered_rows(seed, 12, (0, 0, 1, 1))]

            def column(position: int, length: int) -> int:
                return sum(((rows[time] >> (position - 1)) & 1
                            if position else (0, 0, 1, 1)[time % 4]) << time
                           for time in range(length))

            for length in (1, 2, 7, 8, 9, 11, 12, 13):
                for position in (1, 2, 7, 19, 33):
                    self.assertEqual(open_predecessor(column(position, length),
                                                      column(position + 1, length), length),
                                     (column(position - 1, length - 1),
                                      column(position, length - 1)))

    def test_open_inverse_checks_the_observed_length(self) -> None:
        for left, center, length in ((-1, 0, 1), (True, 0, 1), (0, True, 1),
                                     (0, 0, 0), (0, 0, -1), (0, 0, True),
                                     (0, 0, 1.0), (2, 0, 1), (0, 2, 1)):
            with self.assertRaises(ValueError):
                open_predecessor(left, center, length)
        self.assertEqual(open_predecessor(1, 1, 1), (0, 0))

    def test_quiet_prefix_bounds_and_finite_zero_suffix_lifts(self) -> None:
        paths = verify_periodic_interfaces()["paths"]
        agreements = quiet_prefix_agreements(paths)
        checked = verify_quiet_prefix_bounds(paths, agreements)
        self.assertEqual(checked["numbered_rule_cells"], 1580)
        a, b, c = checked["branches"]
        self.assertEqual(a["maximum_microsteps_minus_prefix_cells"], 1)
        self.assertEqual(c["maximum_microsteps_minus_prefix_cells"], 3)
        self.assertEqual(b["first_exact_quiet_prefix_cells"], 11)
        self.assertEqual(b["first_exact_quiet_prefix_packed"], 10)
        self.assertEqual(b["additional_prefix_cells_period"], 7)
        self.assertEqual([row["finite_seed"] for row in checked["finite_quiet_lift_witnesses"]],
                         [7682, 4106])

    def test_open_prefix_obstructions_retain_the_end_of_the_observation(self) -> None:
        for wall, columns, length, prefixes, compatible in (
                (246, (83,) * 8, 8, (62, 63, 64), (False, True, True)),
                (3948, (422, 1446, 422, 1446, 1446), 12,
                 (56, 57, 58), (False, True, False)),
                (224, (176,) * 3, 8, (10, 11, 12), (False, True, False))):
            samples = length * len(columns)
            pair = (sum(wall << (length * index) for index in range(len(columns))),
                    sum(value << (length * index) for index, value in enumerate(columns)))
            for prefix, expected in zip(prefixes, compatible):
                current = pair
                remaining = samples
                for _ in range(prefix):
                    current = open_predecessor(*current, remaining)
                    remaining -= 1
                quiet = (sum(int(time % 4 >= 2) << time for time in range(remaining)),
                         sum(int(time % 4 in (1, 2)) << time for time in range(remaining)))
                self.assertEqual(current == quiet, expected)

    def test_changed_quiet_agreements_and_damaged_closing_edges_are_rejected(self) -> None:
        paths = verify_periodic_interfaces()["paths"]
        agreements = quiet_prefix_agreements(paths)
        changed = {label: list(values) for label, values in agreements.items()}
        changed["a"][0] = 1
        omitted = {label: list(values) for label, values in agreements.items()}
        omitted["c_left"].pop()
        false_match = {label: list(values) for label, values in agreements.items()}
        false_match["c_left"][0] = None
        boolean = {label: list(values) for label, values in agreements.items()}
        boolean["a"][0] = False
        for invalid in (changed, omitted, false_match, boolean):
            with self.assertRaises(AssertionError):
                verify_quiet_prefix_bounds(paths, invalid)
        broken_path = {label: list(path) for label, path in paths.items()}
        broken_path["c_left"][-1] = (0, 0)
        with self.assertRaises(AssertionError):
            verify_quiet_prefix_bounds(broken_path, agreements)

    def test_saved_entry_certificate_retains_all_selector_edges_and_interface_paths(self) -> None:
        certificate = json.loads((HERE / "entry-return-certificate.json").read_text())
        self.assertEqual({int(head): frozenset(after)
                          for head, after in certificate["selector_successors"].items()},
                         selector_graph())
        self.assertEqual({int(head): value for head, value in certificate["itinerary_ranks"].items()},
                         itinerary_ranks())
        self.assertEqual({label: [tuple(pair) for pair in path]
                          for label, path in certificate["periodic_interface_paths"].items()},
                         verify_periodic_interfaces()["paths"])
        self.assertEqual(certificate["quiet_prefix_agreements"],
                         quiet_prefix_agreements(certificate["periodic_interface_paths"]))

    def test_infinite_periodic_control_and_finite_truncations_are_distinct(self) -> None:
        checked = verify_periodic_control()
        self.assertFalse(checked["finite_seed"])
        self.assertEqual(checked["block_heads"], [0, 10, 0])
        for returns in (1, 2, 3, 17):
            width = 8 * returns + 4
            prefix = sum(((PERIODIC_CONTROL_ROW >> ((position + 1) % PERIODIC_CONTROL_WIDTH)) & 1)
                         << position for position in range(width))
            for remote in (0, 1 << width):
                row = prefix | remote
                for _ in range(returns):
                    kind, duration, row = first_return(row)
                    self.assertEqual((kind, duration), ("zero_return", 2))
        with patch("entry_returns.PERIODIC_CONTROL_ROW", PERIODIC_CONTROL_ROW ^ 2):
            with self.assertRaises(AssertionError):
                verify_periodic_control()


if __name__ == "__main__":
    unittest.main()
