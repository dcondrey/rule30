"""Exact bounded returns before entry to K union D under drive 0001."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path

from history_rank import predecessor, repeat_column
from quiet_returns import QUIET_HEADS, ranks
from supports import nonnegative
from survivors import macro
from verify import numbered_block, numbered_rows
from zero_suffix import cap_states, finite_predecessor, finite_predecessor_with_wall


HERE = Path(__file__).resolve().parent
DRIVE = (0, 0, 0, 1)
TARGET = frozenset((4, 8, 12, 14))
TWO_BLOCK_RETURN_HEADS = frozenset((7, 11, 15, 16, 23, 27, 31))
RETURN_DRIVES = (
    (TWO_BLOCK_RETURN_HEADS - {16}, (0, 1, 1, 0, 1, 1, 1, 1)),
    (frozenset((16,)), (0, 0, 0, 0, 0, 1, 1, 1)),
    (QUIET_HEADS, (0, 0, 1, 1, 0, 1, 1, 0, 1, 1, 1, 1)),
)
STABLE_TWO_BLOCK_HEADS = frozenset((15, 23, 31))
STABLE_THREE_BLOCK_HEADS = QUIET_HEADS - {6}
PERIODIC_CONTROL_WIDTH = 80
PERIODIC_CONTROL_ROW = 0x27FB245B74537588C1E0


def head_graph() -> dict[int, frozenset[int]]:
    return {head: frozenset(macro(head | (tail << 4), DRIVE) & 15 for tail in range(16))
            for head in range(16)}


def entry_ranks(graph: dict[int, frozenset[int]]) -> dict[int, int]:
    bad = set(range(1, 16)) - TARGET
    return ranks({head: graph[head] & bad for head in bad})


def verify_heads(graph: dict[int, frozenset[int]], rank: dict[int, int]) -> dict:
    assert set(graph) == set(range(16))
    assert set(rank) == set(range(1, 16)) - TARGET
    assert all(type(value) is int and value > 0 for value in rank.values())
    for head in range(16):
        expected = frozenset(numbered_block(head, tail, 4, DRIVE)[0] for tail in range(16))
        assert graph[head] == expected
        if head in TARGET:
            assert expected <= TARGET
        elif head:
            for after in expected & rank.keys():
                assert rank[after] < rank[head]
    assert max(rank.values()) == 2
    assert 0 not in graph[0] and not graph[0] & TARGET
    return {"complete_four_cell_cones": 256, "maximum_rank_outside_0000_and_target": 2,
            "maximum_first_positive_return_or_entry_blocks": 3}


def first_return(row: int) -> tuple[str, int, int]:
    nonnegative(row, "row")
    if row & 15:
        raise ValueError("initial row must have head 0000")
    for block in range(1, 4):
        row = macro(row, DRIVE)
        if row & 15 in TARGET:
            return "entry", block, row
        if row & 15 == 0:
            return "zero_return", block, row
    raise AssertionError("the three-block return theorem was violated")


def return_drive(core: int) -> tuple[int, ...] | None:
    nonnegative(core, "core")
    for heads, drive in RETURN_DRIVES:
        if core & 31 in heads:
            return drive
    return None


def tail_return(core: int) -> tuple[int, int] | None:
    drive = return_drive(core)
    if drive is None:
        return None
    return len(drive) // 4, macro(core, drive)


def return_predecessor(row: int) -> int | None:
    nonnegative(row, "row")
    if row & 15:
        raise ValueError("return row must have head 0000")
    result = None
    for blocks in (2, 3):
        before = row
        for time in range(4 * blocks - 1, -1, -1):
            before = finite_predecessor(before, DRIVE[time % 4])
            if before is None:
                break
        if before is None or before & 15:
            continue
        kind, duration, after = first_return(before)
        if kind == "zero_return" and duration == blocks:
            assert after == row
            assert result is None
            result = before
    return result


def verify_return_cones() -> dict:
    cells = 0
    for core in range(256):
        rows = list(numbered_rows(core << 4, 8, DRIVE))
        cells += sum(map(len, rows))
        final = rows[-1]
        head = sum(bit << position for position, bit in enumerate(final[:4]))
        head_type = core & 31
        if head_type in TWO_BLOCK_RETURN_HEADS:
            assert head == 0
        elif head_type in QUIET_HEADS:
            assert head == 10
        else:
            assert head in TARGET
    counts: Counter = Counter()
    for seed in range(0, 1 << 16, 16):
        kind, block, after = first_return(seed)
        rows = list(numbered_rows(seed, 4 * block, DRIVE))
        packed = [sum(bit << position for position, bit in enumerate(row)) for row in rows[::4]]
        assert packed[-1] == after
        assert all(row & 15 not in TARGET | {0} for row in packed[1:-1])
        assert (after & 15 in TARGET) == (kind == "entry")
        if kind == "zero_return":
            assert return_predecessor(after) == seed
            drive = return_drive(seed >> 4)
            assert drive == tuple(row[3] for row in rows[:-1])
            assert tail_return(seed >> 4) == (block, after >> 4)
        else:
            assert return_drive(seed >> 4) is None
            assert tail_return(seed >> 4) is None
        assert block in (2, 3)
        counts[(kind, block)] += 1
        cells += sum(map(len, rows))
    assert first_return(32)[:2] == ("zero_return", 3)
    return {"complete_sixteen_cell_return_cones": 4096, "numbered_rule_cells": cells,
            "complete_twelve_cell_two_block_cones": 256,
            "first_return_kind_and_time_initial_bits": 9,
            "outcomes": [{"kind": kind, "blocks": blocks, "cones": count}
                         for (kind, blocks), count in sorted(counts.items())],
            "complete_row_branch_drives": [
                {"core_residues_mod_32": sorted(heads),
                 "drive": "".join(map(str, drive)), "blocks": len(drive) // 4}
                for heads, drive in RETURN_DRIVES],
            "sharp_three_block_return_seed": 32}


def selector_graph() -> dict[int, frozenset[int]]:
    return {head: frozenset(macro(head | (tail << 5), drive) & 31
                            for tail in range(1 << len(drive)))
            for heads, drive in RETURN_DRIVES for head in heads}


def itinerary_ranks() -> dict[int, int]:
    return {head: (3 if head == 16 else 2 if head in QUIET_HEADS
                   else 1 if head in STABLE_TWO_BLOCK_HEADS else 4)
            for heads, _ in RETURN_DRIVES for head in heads}


def verify_selectors(graph: dict[int, frozenset[int]], rank: dict[int, int]) -> dict:
    active = frozenset(head for heads, _ in RETURN_DRIVES for head in heads)
    assert set(graph) == set(rank) == active
    assert all(type(value) is int and value > 0 for value in rank.values())
    cones = cells = 0
    columns = {drive: set() for _, drive in RETURN_DRIVES}
    for heads, drive in RETURN_DRIVES:
        for head in heads:
            expected = set()
            for tail in range(1 << len(drive)):
                core = head | (tail << 5)
                rows = list(numbered_rows(core, len(drive), drive))
                after = sum(bit << position for position, bit in enumerate(rows[-1][:5]))
                assert after == macro(core, drive) & 31
                expected.add(after)
                if after in heads:
                    columns[drive].add(sum(row[0] << time
                                           for time, row in enumerate(rows[:-1])))
                cones += 1
                cells += sum(map(len, rows))
            assert graph[head] == expected
            assert not expected & {7, 11, 27}
            assert 16 not in expected or head == 16
            for after in expected & active:
                assert rank[after] <= rank[head]
                if return_drive(after) != drive or head in {7, 11, 27}:
                    assert rank[after] < rank[head]
    assert rank == itinerary_ranks()
    assert all(graph[head] & active <= STABLE_TWO_BLOCK_HEADS
               for head in STABLE_TWO_BLOCK_HEADS)
    assert all(graph[head] & active <= QUIET_HEADS | STABLE_TWO_BLOCK_HEADS
               for head in QUIET_HEADS)
    assert all(not graph[head] & {6} for head in STABLE_THREE_BLOCK_HEADS)
    assert graph[16] & active <= {16, 6}
    assert [columns[drive] for _, drive in RETURN_DRIVES] == [{83}, {176}, {422, 1446}]
    return {"complete_selector_cones": cones, "numbered_rule_cells": cells,
            "maximum_initial_dependency_cells": 17,
            "successor_residues_mod_32": {str(head): sorted(graph[head]) for head in sorted(graph)},
            "nonincreasing_regime_ranks": rank,
            "maximum_wall_word_changes": 2,
            "stable_two_block_residues_mod_32": sorted(STABLE_TWO_BLOCK_HEADS),
            "stable_three_block_residues_mod_32": sorted(STABLE_THREE_BLOCK_HEADS),
            "same_branch_first_cell_columns": [
                {"drive": "".join(map(str, drive)), "packed_columns": sorted(columns[drive])}
                for _, drive in RETURN_DRIVES],
            "scope": "Every infinite guarded P itinerary eventually uses one fixed wall word. The rank bounds switches, not the duration of a constant-wall run; finite termination remains unproved."}


def verify_periodic_interfaces() -> dict:
    paths = {}
    checked = []
    cells = 0
    for label, (_, drive), column, expected in zip(
            ("a", "b", "c_left"), RETURN_DRIVES, (83, 176, 422), ((0, 80), (10, 7), (7, 60))):
        length = len(drive)
        wall = sum(bit << time for time, bit in enumerate(drive))
        pair = wall, column
        if label == "c_left":
            pair = predecessor(*pair, length)
            assert pair == predecessor(wall, 1446, length) == (2136, wall)
            for neighbor in (422, 1446):
                for time in range(length):
                    gate = (4 * ((2136 >> time) & 1) + 2 * ((wall >> time) & 1)
                            + ((neighbor >> time) & 1))
                    assert (30 >> gate) & 1 == (wall >> ((time + 1) % length)) & 1
                    cells += 1
        seen = {}
        path = []
        while pair not in seen:
            assert len(path) < 256
            seen[pair] = len(path)
            path.append(pair)
            before = predecessor(*pair, length)
            assert before[1] == pair[0]
            for time in range(length):
                gate = (4 * ((before[0] >> time) & 1) + 2 * ((pair[0] >> time) & 1)
                        + ((pair[1] >> time) & 1))
                assert (30 >> gate) & 1 == (pair[0] >> ((time + 1) % length)) & 1
                cells += 1
            pair = before
        cycle_start = seen[pair]
        cycle_length = len(path) - cycle_start
        assert (cycle_start, cycle_length) == expected
        quiet = (repeat_column(12, length // 4), repeat_column(6, length // 4))
        quiet_offsets = [offset for offset, state in enumerate(path) if state == quiet]
        assert quiet_offsets == ([11] if label == "b" else [])
        if label == "a":
            recovered = sum((path[(-position) % cycle_length][1] & 1) << position
                            for position in range(cycle_length))
            assert recovered == sum(((PERIODIC_CONTROL_ROW >> ((position + 5) % 80)) & 1)
                                    << position for position in range(80))
        paths[label] = [*path, pair]
        checked.append({"interface": label, "microstep_period": length,
                        "backward_preperiod": cycle_start, "backward_cycle_length": cycle_length,
                        "quiet_wall_pair_offsets": quiet_offsets})
    return {"interfaces": checked, "numbered_rule_cells": cells, "paths": paths,
            "scope": "The only globally time-periodic infinite H orbit avoiding entry is the period-eight control, up to its H phase. No temporal periodicity is asserted for a general finite-seed nonhalting orbit."}


def open_predecessor(left: int, center: int, length: int) -> tuple[int, int]:
    """Recover one column to the left, losing the unobserved last sample."""
    nonnegative(left, "left")
    nonnegative(center, "center")
    if type(length) is not int or length < 1:
        raise ValueError("length must be a positive integer")
    if max(left.bit_length(), center.bit_length()) > length:
        raise ValueError("columns must fit the observed length")
    mask = (1 << (length - 1)) - 1
    return ((left >> 1) ^ (left | center)) & mask, left & mask


def quiet_prefix_agreements(paths: dict) -> dict[str, list[int | None]]:
    result = {}
    for label, path in paths.items():
        length = 12 if label == "c_left" else 8
        quiet = repeat_column(12, length // 4), repeat_column(6, length // 4)
        agreements = []
        for left, center in path[:-1]:
            difference = (left ^ quiet[0]) | (center ^ quiet[1])
            agreements.append((difference & -difference).bit_length() - 1
                              if difference else None)
        result[label] = agreements
    return result


def verify_quiet_prefix_bounds(paths: dict, agreements: dict) -> dict:
    assert set(paths) == set(agreements) == {"a", "b", "c_left"}
    checked = []
    cells = 0
    for label, length, start, cycle in (("a", 8, 0, 80), ("b", 8, 10, 7),
                                       ("c_left", 12, 7, 60)):
        path = paths[label]
        assert len(path) == start + cycle + 1
        assert tuple(path[-1]) == tuple(path[start])
        assert len(set(map(tuple, path[:-1]))) == len(path) - 1
        assert tuple(path[0]) == {"a": (246, 83), "b": (224, 176),
                                 "c_left": (2136, 3948)}[label]
        expected = []
        for pair, before in zip(path, path[1:]):
            assert all(type(value) is int and 0 <= value < 1 << length
                       for value in (*pair, *before))
            assert before[1] == pair[0]
            first_difference = None
            for time in range(length):
                gate = (4 * ((before[0] >> time) & 1) + 2 * ((pair[0] >> time) & 1)
                        + ((pair[1] >> time) & 1))
                assert (30 >> gate) & 1 == (pair[0] >> ((time + 1) % length)) & 1
                desired = int(time % 4 >= 2), int(time % 4 in (1, 2))
                actual = (pair[0] >> time) & 1, (pair[1] >> time) & 1
                if first_difference is None and actual != desired:
                    first_difference = time
                cells += 1
            expected.append(first_difference)
        assert all(value is None or type(value) is int for value in agreements[label])
        assert agreements[label] == expected
        if label == "b":
            assert [offset for offset, value in enumerate(expected) if value is None] == [11]
            recovered = sum((path[index][0] & 1) << (10 - index) for index in range(11))
            assert recovered == 10
            checked.append({"branch": "b", "first_exact_quiet_prefix_cells": 11,
                            "first_exact_quiet_prefix_packed": recovered,
                            "additional_prefix_cells_period": 7})
            continue
        assert all(value is not None for value in expected)
        assert max(expected) == 4
        offset = int(label == "c_left")
        possibilities = [(index + offset, lag) for index, value in enumerate(expected)
                         for lag in range(1, value + 1)
                         if (index + offset + lag) % length == 0]
        assert possibilities == ([(63, 1)] if label == "a" else
                                 [(11, 1), (34, 2), (35, 1), (57, 3), (59, 1)])
        maximum_lag = max(lag for _, lag in possibilities)
        assert maximum_lag == (1 if label == "a" else 3)
        assert cycle % length == 0
        if offset:
            for center in (422, 1446):
                first_difference = next(time for time in range(12)
                                        if ((3948 >> time) & 1, (center >> time) & 1)
                                        != (int(time % 4 >= 2), int(time % 4 in (1, 2))))
                assert first_difference == 5
        else:
            assert expected[0] == 0
        checked.append({"branch": "c" if offset else "a", "microsteps_per_return": length,
                        "maximum_pair_agreement_samples": 4,
                        "maximum_microsteps_minus_prefix_cells": maximum_lag,
                        "compatible_shorter_prefix_representatives": possibilities,
                        "exact_quiet_prefix_cells": None})
    witnesses = []
    for label, seed, prefix_cells, branch in (("a", 7682, 9, 0), ("c", 4106, 11, 2)):
        drive = RETURN_DRIVES[branch][1]
        rows = list(numbered_rows(seed, len(drive), (0, 0, 1, 1)))
        packed = [sum(bit << position for position, bit in enumerate(row)) for row in rows]
        assert all(row & 3 == 2 for row in packed[::4])
        assert tuple((row >> (prefix_cells - 1)) & 1 for row in packed[:-1]) == drive
        assert packed[-1] >> prefix_cells == macro(seed >> prefix_cells, drive)
        guard = STABLE_TWO_BLOCK_HEADS if branch == 0 else STABLE_THREE_BLOCK_HEADS
        assert seed >> prefix_cells & 31 in guard
        assert packed[-1] >> prefix_cells & 31 in guard
        witnesses.append({"branch": label, "finite_seed": seed, "prefix_cells": prefix_cells,
                          "guarded_returns": 1,
                          "numbered_rule_cells": sum(map(len, rows[1:]))})
    return {"branches": checked, "numbered_rule_cells": cells,
            "finite_quiet_lift_witnesses": witnesses,
            "scope": "A fixed spatial prefix producing a quiet G lift starting 01 for n consecutive guarded a or c returns needs at least 8*n-1 or 12*n-3 cells, respectively. This excludes fixed-width quiet lifts, not finite constant-wall nonhalting orbits."}


def verify_constant_branch_lift() -> dict:
    assert numbered_block(0, 0, 4, DRIVE)[0] == 1
    for prefix, head, successor in ((10, 0, 34), (34, 1, 10)):
        rows = list(numbered_rows(prefix | (head << 7), 4, (0, 0, 1, 1)))
        assert tuple(row[6] if len(row) > 6 else 0 for row in rows[:-1]) == DRIVE
        assert sum(bit << i for i, bit in enumerate(rows[-1][:7])) == successor
        assert all(state & 2047 != prefix | (head << 7) for state in cap_states())
    checked = cells = 0
    for seed in range(256, 1 << 16, 512):
        kind, blocks, after = first_return(seed)
        assert (kind, blocks) == ("zero_return", 2)
        rows = list(numbered_rows(10 | (seed << 7), 8, (0, 0, 1, 1)))
        packed = [sum(bit << i for i, bit in enumerate(row)) for row in rows[::4]]
        assert packed[1] == 34 | (macro(seed, DRIVE) << 7)
        assert packed[2] == 10 | (after << 7)
        assert [row & 2047 for row in packed[:2]] == [10, 162]
        cells += sum(map(len, rows))
        checked += 1
    return {"complete_eleven_cell_interface_cones": 2,
            "constant_branch_eight_cell_head_cones": 1,
            "complete_sixteen_cell_constant_branch_cones": checked,
            "numbered_rule_cells": cells,
            "lift": "J(u) = 10 + 128*u",
            "quiet_lift_relay_change_per_block": 0,
            "scope": "An eventually constant v=16 mod 32 return itinerary would violate (60); mixed itineraries remain unresolved."}


def recover_wall_history(row: int, steps: int) -> tuple[int, tuple[int, ...]]:
    nonnegative(row, "row")
    nonnegative(steps, "steps")
    wall = []
    for _ in range(steps):
        row, bit = finite_predecessor_with_wall(row)
        wall.append(bit)
    return row, tuple(reversed(wall))


def finite_quiet_lift(tail: int, wall: tuple[int, ...]) -> tuple[int, int]:
    nonnegative(tail, "tail")
    if not isinstance(wall, tuple) or not wall or any(type(bit) is not int or bit not in (0, 1)
                                                    for bit in wall):
        raise ValueError("wall must be a nonempty tuple of integer bits")
    row = tail
    neighbor = 0
    left = sum(bit << time for time, bit in enumerate(wall))
    for time, bit in enumerate(wall):
        neighbor |= (row & 1) << time
        row = macro(row, (bit,))
    prefix = 0
    for remaining in range(len(wall), 0, -1):
        prefix |= (left & 1) << (remaining - 1)
        if remaining > 1:
            left, neighbor = open_predecessor(left, neighbor, remaining)
    return 522 | (prefix << 14) | (tail << (14 + len(wall))), 14 + len(wall)


def verify_complete_suffix_projections() -> dict:
    inverse_cells = 0
    for length in range(1, 5):
        for packed_wall in range(1 << length):
            wall = tuple((packed_wall >> time) & 1 for time in range(length))
            for seed in range(16):
                rows = list(numbered_rows(seed, length, wall))
                after = sum(bit << position for position, bit in enumerate(rows[-1]))
                assert recover_wall_history(after, length) == (seed, wall)
                inverse_cells += sum(map(len, rows))
    witnesses = []
    for label, branch, guard, tail, returns in (
            ("a", 0, STABLE_TWO_BLOCK_HEADS, 15, 1),
            ("a", 0, STABLE_TWO_BLOCK_HEADS, 527, 5),
            ("c", 2, STABLE_THREE_BLOCK_HEADS, 2, 3),
            ("c", 2, STABLE_THREE_BLOCK_HEADS, 4114, 6)):
        wall = RETURN_DRIVES[branch][1] * returns
        seed, prefix_cells = finite_quiet_lift(tail, wall)
        tail_row = tail
        for _ in range(returns + 1):
            assert tail_row & 31 in guard
            tail_row = macro(tail_row, RETURN_DRIVES[branch][1])
        rows = list(numbered_rows(seed, len(wall), (0, 0, 1, 1)))
        assert all(not row[0] for row in rows[::4])
        assert all(sum(bit << position for position, bit in enumerate(row[:14])) in cap_states()
                   for row in rows[::4])
        observed_wall = tuple(row[prefix_cells - 1] for row in rows[:-1])
        assert observed_wall == wall
        after = sum(bit << position for position, bit in enumerate(rows[-1]))
        projected = after >> prefix_cells
        assert projected == macro(tail, wall)
        assert recover_wall_history(projected, len(wall)) == (tail, wall)
        assert seed.bit_length() - tail.bit_length() == prefix_cells
        assert after.bit_length() - projected.bit_length() == prefix_cells
        witnesses.append({"branch": label, "tail": tail, "guarded_returns": returns,
                          "microsteps": len(wall), "prefix_cells": prefix_cells,
                          "lifted_seed": str(seed), "initial_cap": 522,
                          "numbered_rule_cells": sum(map(len, rows))})
    return {"complete_wall_histories": 480, "numbered_inverse_rule_cells": inverse_cells,
            "finite_interval_lift_witnesses": witnesses,
            "scope": "Complete finite-row suffix projections at synchronized returns force a "
                     "fixed cut and the exact branch wall history, even if moving cuts were allowed. "
                     "Every finite wall observation has a capped quiet lift with M+14 prefix cells. "
                     "These are obstructions and finite lifts, not termination proofs."}


def verify_periodic_control() -> dict:
    width = PERIODIC_CONTROL_WIDTH
    initial = row = PERIODIC_CONTROL_ROW
    mask = (1 << width) - 1
    wall = []
    heads = []
    for time in range(8):
        wall.append(row & 1)
        if time % 4 == 0:
            heads.append((row >> 1) & 15)
        bits = tuple((row >> position) & 1 for position in range(width))
        numbered = sum(((30 >> (4 * bits[(position - 1) % width]
                                + 2 * bits[position] + bits[(position + 1) % width])) & 1)
                       << position for position in range(width))
        left = ((row << 1) & mask) | (row >> (width - 1))
        right = (row >> 1) | ((row & 1) << (width - 1))
        row = left ^ (row | right)
        assert row == numbered
    assert row == initial
    assert tuple(wall) == DRIVE * 2
    assert heads == [0, 10]
    return {"finite_seed": False, "spatial_period": width,
            "packed_spatial_row_wall_at_bit_zero": str(initial),
            "microstep_period": 8, "wall": "00010001", "block_heads": [0, 10, 0],
            "fixed_tail_return_residue_mod_32": (initial >> 5) & 31,
            "numbered_rule_cells": 8 * width,
            "scope": "An explicit infinite periodic right tail avoids entry forever; its finite truncations have arbitrarily long transients, not a certified infinite lifetime."}


def main() -> None:
    graph = head_graph()
    rank = entry_ranks(graph)
    checked = verify_heads(graph, rank)
    returns = verify_return_cones()
    selectors = selector_graph()
    regime_ranks = itinerary_ranks()
    itineraries = verify_selectors(selectors, regime_ranks)
    interfaces = verify_periodic_interfaces()
    agreements = quiet_prefix_agreements(interfaces["paths"])
    prefix_bounds = verify_quiet_prefix_bounds(interfaces["paths"], agreements)
    projections = verify_complete_suffix_projections()
    lift = verify_constant_branch_lift()
    control = verify_periodic_control()
    artifact = json.dumps({"heads": {str(head): sorted(after) for head, after in graph.items()},
                           "ranks": rank,
                           "selector_successors": {str(head): sorted(after)
                                                   for head, after in sorted(selectors.items())},
                           "itinerary_ranks": regime_ranks,
                           "periodic_interface_paths": interfaces["paths"],
                           "quiet_prefix_agreements": agreements}, separators=(",", ":")) + "\n"
    name = "entry-return-certificate.json"
    (HERE / name).write_text(artifact)
    report = {
        "status": "passed",
        "scope": "All-tail bounded return to head 0000 before K union D entry; exact complete-row first-return operator, eventual constant wall word with at most two switches, unique globally time-periodic infinite entry avoider at every period, linear prefix-length obstructions to quiet lifts, rigidity of synchronized complete finite suffix projections, and capped quiet realizations of arbitrary finite wall observations. Iteration termination for arbitrary finite seeds remains unproved.",
        "heads": checked, "returns": returns, "constant_branch_quiet_lift": lift,
        "itinerary_reduction": itineraries,
        "periodic_interfaces": {key: value for key, value in interfaces.items() if key != "paths"},
        "quiet_prefix_bounds": prefix_bounds,
        "complete_suffix_projections": projections,
        "infinite_periodic_control": control,
        "certificate": name, "certificate_sha256": hashlib.sha256(artifact.encode()).hexdigest(),
        "sha256": {filename: hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
                   for filename in ("RESULTS.md", "entry_returns.py", "test_entry_returns.py",
                                    "history_rank.py", "quiet_returns.py", "survivors.py",
                                    "verify.py", "zero_suffix.py")},
    }
    (HERE / "entry-return-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"status": "passed", "heads": checked, "returns": returns,
                      "itinerary_reduction": itineraries,
                      "periodic_interfaces": report["periodic_interfaces"],
                      "quiet_prefix_bounds": prefix_bounds,
                      "complete_suffix_projections": projections,
                      "constant_branch_quiet_lift": lift,
                      "infinite_periodic_control": control}, indent=2))


if __name__ == "__main__":
    main()
