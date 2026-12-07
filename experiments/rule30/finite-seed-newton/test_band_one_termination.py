from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from band_one_termination import ENTRY, TAIL, verify
from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from relay_noncrossing import compile_program
from verify import numbered_rows
from zero_suffix import DRIVE, cap_prefix_width


class BandOneTerminationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.directory = TemporaryDirectory(prefix="rule30-band-one-test-")
        cls.addClassCleanup(cls.directory.cleanup)
        cls.entry_checker = Path(cls.directory.name) / "entry"
        cls.tail_checker = Path(cls.directory.name) / "tail"
        compile_program("check_band_one_entry.c", cls.entry_checker)
        compile_program("check_band_240_shared_tail.c", cls.tail_checker)
        cls.certificate = json.loads(ENTRY.read_text())
        cls.tree = json.loads(TAIL.read_text())

    def test_complete_entry_and_shared_tail_coverage(self) -> None:
        result = verify(self.certificate, self.tree, self.entry_checker, self.tail_checker)
        self.assertEqual(result["entry"]["normalized_cones"], 461344)
        self.assertEqual(result["entry"]["physical_cones"], 25328)
        self.assertEqual(result["shared_tail"]["checked_cones"], 802560)
        self.assertEqual(result["shared_tail"]["row_bound"], 47234)
        self.assertEqual(result["admissible_row_bound"], 328549)

    def test_false_entry_descent_is_rejected(self) -> None:
        altered = deepcopy(self.certificate)
        state = next(row for row in altered["normalized"] if row[1] == 0 and row[2] > 1)
        state[2] = 1
        with self.assertRaisesRegex(AssertionError, "descend"):
            verify(altered, self.tree, self.entry_checker, self.tail_checker)

    def test_physical_domain_and_child_root_must_match(self) -> None:
        altered = deepcopy(self.certificate)
        altered["physical"][0][0] = 0
        with self.assertRaises(AssertionError):
            verify(altered, self.tree, self.entry_checker, self.tail_checker)
        tree = deepcopy(self.tree)
        tree["parent"][0] = 0
        with self.assertRaisesRegex(AssertionError, "root mismatch"):
            verify(self.certificate, tree, self.entry_checker, self.tail_checker)

    def test_upper_return_refills_the_entry_rank_by_twenty_one(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"]}
        for seed in (15754, 15754 + (1 << 66)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for t, row in enumerate(numbered_rows(seed, 12, DRIVE)) if t % 4 == 0)
            states = tuple(normalize(row) for row in rows)
            self.assertEqual(tuple(d for d, v in states), (0, 1, 2, 1))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in states))
            keys = [(v & 16383) | (d << 14) for d, v in (states[1], states[3])]
            self.assertEqual(keys, [18406, 29250])
            self.assertEqual(tuple(q[key] for key in keys), (1, 22))

    def test_peak_and_seen_low_keys_do_not_pay_the_return_refill(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"]}
        base = debt_orbit(33674, 24)
        self.assertEqual(base[1], (1, 4454))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), 121)
        for seed in (33674, 33674 + (1 << 121), 33674 + (1 << 181)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for t, row in enumerate(numbered_rows(seed, 96, DRIVE)) if t % 4 == 0)
            states = tuple(normalize(row) for row in rows)
            self.assertEqual(states, debt_orbit(seed, 24))
            self.assertEqual(tuple((d, v & 16383) for d, v in states),
                             tuple((d, v & 16383) for d, v in base))
            self.assertEqual((states[6][0], states[18][0]), (1, 1))
            self.assertTrue(all(d == 2 for d, v in states[7:18]))
            self.assertEqual(max(d for d, v in states[:7]), 2)
            self.assertEqual(max(d for d, v in states[:19]), 2)
            before = {(v & 16383) | (d << 14) for d, v in states[:7] if d <= 1}
            after = {(v & 16383) | (d << 14) for d, v in states[:19] if d <= 1}
            self.assertEqual(before, after)
            keys = [(v & 16383) | (d << 14) for d, v in (states[6], states[18])]
            self.assertEqual(tuple(q[key] for key in keys), (1, 4))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in states[:24]))
            self.assertEqual(cap_prefix_width(states[-1][1]), 14)
            self.assertEqual(states[-1][1] & 16383, 4618)

    def test_same_peak_refill_minimum_through_eighteen_blocks(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"]}

        def first_refill(seed: int) -> tuple[int, int, int, int, int] | None:
            maximum = 0
            enter = None
            enter_peak = enter_q = previous_q = None
            for time, row in enumerate(numbered_rows(seed, 72, DRIVE)):
                if time % 4:
                    continue
                physical = sum(bit << j for j, bit in enumerate(row))
                if physical & 3 != 2:
                    break
                d, v = normalize(physical)
                if d > 2 or cap_prefix_width(v) is not None:
                    break
                old_max = maximum
                maximum = max(maximum, d)
                if d == 2:
                    if enter is None:
                        enter = time // 4 - 1
                        enter_peak, enter_q = old_max, previous_q
                    continue
                current = q[(v & 16383) | (d << 14)]
                if enter is not None:
                    if maximum == enter_peak and current > enter_q:
                        return enter, time // 4, enter_q, current, maximum
                    enter = None
                previous_q = current
            return None

        for seed in range(2, 33674, 4):
            if seed & 127 != 2:
                self.assertIsNone(first_refill(seed), seed)
        self.assertEqual(first_refill(33674), (6, 18, 1, 4, 2))

    def test_whole_zero_return_refills_the_entry_rank_by_five(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"]}
        saved = json.loads((ENTRY.parent / "zero-return-rank-refill.json").read_text())
        base = debt_orbit(2506122, 20)
        self.assertEqual(base, tuple(tuple(state) for state in saved["orbit_to_exit"]))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), 94)
        for seed in (2506122, 2506122 + (1 << 94), 2506122 + (1 << 154)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for t, row in enumerate(numbered_rows(assemble(2, seed), 80, DRIVE))
                         if t % 4 == 0)
            states = tuple((m - 2, v) for m, v in map(normalize, rows))
            self.assertEqual(states, debt_orbit(seed, 20))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in states),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in base))
            self.assertEqual(tuple(d for d, v in states[:10]), (0, 1, 2, 1, 1, 1, 1, 1, 1, 0))
            self.assertEqual(tuple(q[v & 16383] for d, v in (states[0], states[9])), (21, 26))
            self.assertTrue(all(d >= 0 and cap_prefix_width(v) is None for d, v in states[:20]))
            self.assertEqual(states[-1][0], -1)
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in states))

    def test_zero_return_refill_minimum_in_its_fixed_prefix_class(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"]}
        for tail in range(153):
            seed = 15754 + (tail << 14)
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for t, row in enumerate(numbered_rows(assemble(2, seed), 36, DRIVE))
                         if t % 4 == 0)
            states = tuple((m - 2, v) for m, v in map(normalize, rows))
            valid = all(d > 0 and cap_prefix_width(v) is None for d, v in states[1:9])
            valid = valid and states[9][0] == 0 and cap_prefix_width(states[9][1]) is None
            valid = valid and any(d >= 2 for d, v in states[1:9])
            valid = valid and q.get(states[9][1] & 16383, 0) > 21
            self.assertEqual(valid, tail == 152, seed)

    def test_zero_change_pair_refunds_the_recency_inversion_charge(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"] if key < 16384}
        labels = sorted(q, key=lambda p: (q[p], p))
        order = {p: i for i, p in enumerate(labels)}
        self.assertEqual(len(labels), 3953)
        base = debt_orbit(2210, 16)
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), 78)
        for seed in (2210, 2210 + (1 << 78), 2210 + (1 << 138)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for t, row in enumerate(numbered_rows(assemble(2, seed), 64, DRIVE))
                         if t % 4 == 0)
            states = tuple((m - 2, v) for m, v in map(normalize, rows))
            self.assertEqual(states, debt_orbit(seed, 16))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in states),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in base))
            self.assertTrue(all(d == 0 for d, v in states[:16]))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in states))
            self.assertEqual(states[-1][0], -1)
        permutation = list(reversed(labels))
        snapshots = []
        for d, v in base[:5]:
            p = v & 16383
            permutation.remove(p)
            permutation.insert(0, p)
            snapshots.append(tuple(permutation))
        self.assertEqual(snapshots[2][:3], (6306, 10, 2210))
        self.assertEqual(snapshots[3][:3], (10, 6306, 2210))
        self.assertEqual(snapshots[2], snapshots[4])
        self.assertEqual(snapshots[2][2:], snapshots[3][2:])
        counts = []
        for snapshot in snapshots[2:5]:
            values = [order[p] for p in snapshot]
            counts.append(sum(a > b for i, a in enumerate(values) for b in values[i + 1:]))
        self.assertEqual(counts, [7809684, 7809683, 7809684])

    def test_recency_inversion_violation_minimum_through_four(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"] if key < 16384}
        labels = sorted(q, key=lambda p: (q[p], p))
        order = {p: i for i, p in enumerate(labels)}
        for seed in range(6, 2211, 4):
            if seed & 127 == 2:
                continue
            permutation = list(reversed(labels))
            previous = None
            violation = None
            for t, row in enumerate(numbered_rows(assemble(2, seed), 16, DRIVE)):
                if t % 4:
                    continue
                m, v = normalize(sum(bit << j for j, bit in enumerate(row)))
                d, k = m - 2, t // 4
                if d < 0 or cap_prefix_width(v) is not None:
                    break
                if d:
                    continue
                p = v & 16383
                if p not in q:
                    break
                position = permutation.index(p)
                change = sum(1 if order[a] < order[p] else -1 for a in permutation[:position])
                if previous is not None and change > -(k > previous + 1):
                    violation = (k, change, p)
                    break
                permutation.pop(position)
                permutation.insert(0, p)
                previous = k
            self.assertEqual(violation, (4, 1, 6306) if seed == 2210 else None, seed)

    def test_actual_positive_return_restores_the_entire_zero_recency_list(self) -> None:
        q = {key: rank for key, group, rank in self.certificate["normalized"] if key < 16384}
        labels = sorted(q, key=lambda p: (q[p], p))
        saved = json.loads((ENTRY.parent / "zero-return-recency-cycle.json").read_text())
        base = debt_orbit(19091814, 45)
        self.assertEqual(base, tuple(tuple(state) for state in saved["orbit_to_exit"]))
        self.assertEqual(max(18 + 7 * d + 4 * k for k, (d, v) in enumerate(base)), 194)
        for seed in (19091814, 19091814 + (1 << 194), 19091814 + (1 << 254)):
            rows = tuple(sum(bit << j for j, bit in enumerate(row))
                         for t, row in enumerate(numbered_rows(assemble(2, seed), 180, DRIVE))
                         if t % 4 == 0)
            states = tuple((m - 2, v) for m, v in map(normalize, rows))
            self.assertEqual(states, debt_orbit(seed, 45))
            self.assertEqual(tuple((d, v & ((1 << 18) - 1)) for d, v in states),
                             tuple((d, v & ((1 << 18) - 1)) for d, v in base))
            self.assertTrue(all(d >= 0 for d, v in states[:45]))
            self.assertTrue(all(cap_prefix_width(v) is None for d, v in states))
            self.assertEqual(states[-1][0], -1)
        self.assertEqual(max(d for d, v in base[:6]), 1)
        self.assertEqual(max(d for d, v in base[:21]), 1)
        self.assertTrue(all(d == 1 for d, v in base[6:17]))
        self.assertTrue(all(d == 0 for d, v in base[17:21]))
        for initial in (labels, list(reversed(labels))):
            permutation = list(initial)
            seen = set()
            snapshots = {}
            for k, (d, v) in enumerate(base[:21]):
                if d == 0:
                    p = v & 16383
                    permutation.remove(p)
                    permutation.insert(0, p)
                    seen.add(p)
                if k in (5, 20):
                    snapshots[k] = (tuple(permutation), frozenset(seen))
            self.assertEqual(snapshots[5], snapshots[20])
            self.assertEqual(snapshots[5][0][:5], (3210, 13858, 14922, 7138, 4454))

    def test_realized_zero_recency_cycle_minimum_in_its_prefix_class(self) -> None:
        saved = json.loads((ENTRY.parent / "zero-return-recency-cycle.json").read_text())
        zero_labels = {int(k): v for k, v in saved["debt_zero_labels"].items()}
        for tail in range(1166):
            seed = 4454 + (tail << 14)
            valid = True
            for t, row in enumerate(numbered_rows(seed, 80, DRIVE)):
                if t % 4:
                    continue
                k = t // 4
                physical = sum(bit << j for j, bit in enumerate(row))
                d, v = normalize(physical)
                expected_debt = 0 if k in zero_labels else 1
                if physical & 3 != 2 or d != expected_debt or cap_prefix_width(v) is not None:
                    valid = False
                    break
                if d == 0 and v & 16383 != zero_labels[k]:
                    valid = False
                    break
            self.assertEqual(valid, tail == 1165, seed)
