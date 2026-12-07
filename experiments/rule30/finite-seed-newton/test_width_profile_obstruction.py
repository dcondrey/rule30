from __future__ import annotations

from collections import deque
import unittest

from defect_rank import assemble, normalize
from relay_debt import debt_orbit
from survivors import macro
from verify import numbered_rows
from zero_suffix import DRIVE, cap_prefix_width, inverse_history


def complete_blocks(seed: int, blocks: int) -> tuple[int, ...]:
    return tuple(
        sum(bit << position for position, bit in enumerate(row))
        for time, row in enumerate(numbered_rows(seed, 4 * blocks, DRIVE))
        if time % 4 == 0
    )


class WidthProfileObstructionTest(unittest.TestCase):
    def test_period_eight_columns_only_admit_the_relay_lattice(self) -> None:
        def successors(node: tuple[int, int]) -> tuple[tuple[int, int], ...]:
            left, center = node
            shifted = (center >> 1) | ((center & 1) << 7)
            required = left ^ shifted
            if center & (~required & 255):
                return ()
            fixed = required & (~center & 255)
            result = []
            subset = center
            while True:
                result.append((center, fixed | subset))
                if subset == 0:
                    return tuple(sorted(result))
                subset = (subset - 1) & center

        start = (204, 102)
        graph = {}
        pending = deque((start,))
        seen = {start}
        while pending:
            node = pending.popleft()
            graph[node] = successors(node)
            left, center = node
            independent = tuple(
                (center, right) for right in range(256)
                if all(
                    (30 >> (4 * ((left >> t) & 1) + 2 * ((center >> t) & 1)
                            + ((right >> t) & 1))) & 1
                    == (center >> ((t + 1) % 8)) & 1
                    for t in range(8)
                )
            )
            self.assertEqual(graph[node], independent, node)
            for successor in graph[node]:
                if successor not in seen:
                    seen.add(successor)
                    pending.append(successor)
        self.assertEqual(len(graph), 13101)
        reverse = {node: [] for node in graph}
        degree = {node: len(edges) for node, edges in graph.items()}
        rank = {node: 1 for node in graph}
        for node, edges in graph.items():
            for successor in edges:
                reverse[successor].append(node)
        pending = deque(node for node, count in degree.items() if count == 0)
        live = set(graph)
        while pending:
            node = pending.popleft()
            live.remove(node)
            for before in reverse[node]:
                degree[before] -= 1
                rank[before] = max(rank[before], rank[node] + 1)
                if degree[before] == 0:
                    pending.append(before)
        columns = (204, 102, 187, 170, 204, 136, 136)
        lattice = {(column, columns[(i + 1) % 7])
                   for i, column in enumerate(columns)}
        self.assertEqual(live, lattice)
        for node, edges in graph.items():
            if node in live:
                self.assertEqual(sum(successor in live for successor in edges), 1)
            else:
                for successor in edges:
                    self.assertNotIn(successor, live)
                    self.assertLess(rank[successor], rank[node])

    def test_minimal_sixteen_step_zero_change_witness_dies_at_nineteen(self) -> None:
        for candidate in range(2, 506, 4):
            if candidate & 127 == 2:
                continue
            qualified = True
            for block, row in enumerate(complete_blocks(candidate, 16)):
                if (row & 127 == 2 or cap_prefix_width(row) is not None
                        or (block < 16 and row & 3 != 2)):
                    qualified = False
                    break
            self.assertFalse(qualified, candidate)
        orbit = debt_orbit(506, 19)
        independent = complete_blocks(assemble(2, 506), 19)
        for row, (debt, core) in zip(independent, orbit):
            self.assertEqual(normalize(row), (2 + debt, core))
        self.assertTrue(all(debt == 0 and cap_prefix_width(core) is None
                            for debt, core in orbit[:19]))
        self.assertEqual(orbit[19], (-1, 4771705130332776989257383394))
        actual = complete_blocks(506, 18)
        self.assertTrue(all(row & 1 == 0 for row in actual[:18]))
        self.assertEqual(actual[18] & 1, 1)
        for seed in (506 | (1 << 86), 506 | (1 << 146)):
            padded = debt_orbit(seed, 19)
            self.assertTrue(all(debt == 0 and cap_prefix_width(core) is None
                                for debt, core in padded[:19]))
            self.assertEqual(padded[19][0], -1)
            independent = complete_blocks(assemble(2, seed), 19)
            self.assertEqual(inverse_history(independent[-1], 19)[0], assemble(2, seed))
            for row, (debt, core) in zip(independent, padded):
                self.assertEqual(normalize(row), (2 + debt, core))

    def test_period_two_four_step_bound_fails_at_minimal_seed(self) -> None:
        def qualifies(rows: tuple[int, ...]) -> bool:
            first, second = rows[0] & 16383, rows[1] & 16383
            return all(
                row & 3 == 2 and row & 127 != 2
                and cap_prefix_width(row) is None
                and row & 16383 == (second if block % 2 else first)
                for block, row in enumerate(rows)
            )

        for candidate in range(2, 6306, 4):
            if candidate & 127 != 2:
                self.assertFalse(qualifies(complete_blocks(candidate, 4)), candidate)
        self.assertTrue(qualifies(complete_blocks(6306, 4)))
        actual = complete_blocks(6306, 15)
        self.assertEqual([row & 16383 for row in actual[:6]],
                         [6306, 10, 6306, 10, 6306, 12298])
        self.assertTrue(all(row & 1 == 0 for row in actual[:15]))
        self.assertEqual(actual[15] & 1, 1)
        orbit = debt_orbit(6306, 16)
        self.assertTrue(all(debt == 0 and cap_prefix_width(core) is None
                            for debt, core in orbit[:16]))
        self.assertEqual(orbit[16], (-1, 14890644562375228455148514))
        for row, (debt, core) in zip(complete_blocks(assemble(2, 6306), 16), orbit):
            self.assertEqual(normalize(row), (2 + debt, core))

    def test_zero_change_cycle_edges_and_the_finite_seed_exit(self) -> None:
        for seed, successor, prefix in ((3914, 65250, 16098),
                                        (16098, 249674, 3914)):
            rows = complete_blocks(seed, 1)
            self.assertEqual(rows, (seed, successor))
            self.assertEqual(debt_orbit(seed, 1), ((0, seed), (0, successor)))
            self.assertEqual(successor & 16383, prefix)
            self.assertTrue(all(normalize(row) == (0, row) for row in rows))
            self.assertTrue(all(row & 3 == 2 for row in rows))
            self.assertTrue(all(cap_prefix_width(row) is None for row in rows))
        orbit = debt_orbit(3914, 9)
        self.assertEqual(orbit[2][1] & 16383, 16202)
        self.assertTrue(all(debt == 0 for debt, _ in orbit[:9]))
        self.assertTrue(all(cap_prefix_width(core) is None for _, core in orbit))
        self.assertEqual(orbit[9], (-1, 35823058733415906))
        independent = complete_blocks(assemble(2, 3914), 9)
        for row, (debt, core) in zip(independent, orbit):
            self.assertEqual(normalize(row), (2 + debt, core))
        actual = complete_blocks(3914, 8)
        self.assertTrue(all(row & 1 == 0 for row in actual[:8]))
        self.assertEqual(actual[8] & 1, 1)

    def test_two_projected_traversals_have_no_consistent_initial_cone(self) -> None:
        for tail in range(1 << 16):
            seed = 3914 | (tail << 14)
            matched = 0
            packed = seed
            for time, row in enumerate(numbered_rows(seed, 16, DRIVE)):
                if time % 4:
                    continue
                if time:
                    packed = macro(packed)
                self.assertEqual(sum(bit << position for position, bit in enumerate(row)),
                                 packed)
                target = 16098 if time // 4 % 2 else 3914
                if packed & 16383 != target:
                    break
                matched += 1
            self.assertLess(matched, 5, seed)

    def test_remote_one_preserves_the_guarded_history_and_joins_widths(self) -> None:
        base = complete_blocks(4454, 23)
        states = tuple(normalize(row) for row in base)
        self.assertEqual(inverse_history(base[-1], 23)[0], 4454)
        self.assertTrue(all(row & 1 == 0 for row in base))
        self.assertTrue(all(cap_prefix_width(row) is None for row in base[:-1]))
        self.assertEqual(cap_prefix_width(base[-1]), 14)
        self.assertEqual(states[-1][1] & 16383, 4618)
        self.assertEqual(max(7 * m + 14 + 4 * k
                             for k, (m, _) in enumerate(states[:18])), 85)
        bound = max(7 * m + 14 + 4 * k for k, (m, _) in enumerate(states))
        self.assertEqual(bound, 106)
        self.assertEqual(states[6][0] - states[5][0], 1)
        projected = []
        for width in (bound + 1, bound + 61):
            core = 4454 | (1 << (width - 1))
            self.assertEqual(core.bit_count(), 7)
            self.assertEqual(normalize(core), (0, core))
            for shield in (0, 1):
                initial = assemble(shield, core)
                rows = complete_blocks(initial, 23)
                self.assertEqual(inverse_history(rows[-1], 23)[0], initial)
                for block, (row, (m, v)) in enumerate(zip(rows, states)):
                    counter, actual_core = normalize(row)
                    self.assertEqual(row & 1, 0)
                    self.assertEqual(counter, shield + m)
                    self.assertEqual(actual_core & 16383, v & 16383)
                    self.assertEqual(actual_core.bit_length(), width + 4 * block - 7 * m)
                    self.assertEqual(cap_prefix_width(row) is not None, block == 23)
                endpoints = tuple(
                    (normalize(rows[k])[0], normalize(rows[k])[1].bit_length(),
                     normalize(rows[k])[1] & 16383)
                    for k in (2, 17)
                )
                self.assertEqual(endpoints, ((shield, width + 8, 7138),
                                             (shield, width + 68, 7138)))
                if shield == 0:
                    projected.append(endpoints)
        self.assertEqual(projected[0][1], projected[1][0])

    def test_initial_width_does_not_bound_a_zero_change_run(self) -> None:
        seed = 2210
        self.assertEqual(seed.bit_length(), 12)
        orbit = debt_orbit(seed, 16)
        independent = complete_blocks(assemble(2, seed), 16)
        for row, (debt, core) in zip(independent, orbit):
            self.assertEqual(normalize(row), (2 + debt, core))
        self.assertTrue(all(debt == 0 for debt, _ in orbit[:16]))
        self.assertTrue(all(cap_prefix_width(core) is None for _, core in orbit[:16]))
        self.assertEqual(orbit[16][0], -1)
        self.assertEqual([orbit[k][0] for k in (12, 13, 14)], [0, 0, 0])
        self.assertEqual(orbit[15][1], 2398140102875900877767)
        actual = complete_blocks(seed, 15)
        self.assertEqual(tuple(row for _, row in orbit[:16]), actual)
        self.assertTrue(all(row & 1 == 0 for row in actual[:15]))
        self.assertEqual(actual[15] & 1, 1)


if __name__ == "__main__":
    unittest.main()
