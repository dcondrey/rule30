"""Decide the registered two-block net-one core wave for all spatial tails."""

from __future__ import annotations

from collections import deque
import hashlib
import json
from pathlib import Path

from defect_rank import normalize
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from survivors import macro
from unit_deletion_signature import independent
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states, stopping_witness


HERE = Path(__file__).resolve().parent
SIZE = 1 << 16
MASK = SIZE - 1


def bulk_eight(window: int) -> int:
    row = window
    for _ in range(8):
        row = (row << 1) ^ (row | (row >> 1))
    return row >> 8 & 1


def numbered_eight(window: int) -> int:
    final = None
    for _, cells in enumerate(numbered_rows(window, 8, DRIVE)):
        final = cells
    assert final is not None
    return final[8] if len(final) > 8 else 0


def functional_graph() -> tuple[list[int], list[int], list[list[int]]]:
    mapping = [((state << 1) & MASK) | (bulk_eight(state << 1) ^ (state & 1))
               for state in range(SIZE)]
    indegrees = [0] * SIZE
    ranks = [0] * SIZE
    for target in mapping:
        indegrees[target] += 1
    pending = deque(state for state, degree in enumerate(indegrees) if degree == 0)
    heights = [1] * SIZE
    while pending:
        state = pending.popleft()
        ranks[state] = heights[state]
        target = mapping[state]
        heights[target] = max(heights[target], heights[state] + 1)
        indegrees[target] -= 1
        if indegrees[target] == 0:
            pending.append(target)
    cycles = []
    unseen = {state for state, degree in enumerate(indegrees) if degree}
    while unseen:
        start = min(unseen)
        cycle = [start]
        state = mapping[start]
        while state != start:
            cycle.append(state)
            state = mapping[state]
        unseen.difference_update(cycle)
        cycles.append(cycle)
    for state, target in enumerate(mapping):
        if ranks[target]:
            assert 0 < ranks[state] < ranks[target]
    return mapping, ranks, cycles


def prefix(cycle: list[int], start: int, width: int) -> int:
    at = cycle.index(start)
    return sum((cycle[(at - j) % len(cycle)] & 1) << j for j in range(width))


def audit() -> dict:
    mapping, ranks, cycles = functional_graph()
    for state in range(SIZE):
        low = state << 1
        observed = numbered_eight(low)
        other = numbered_eight(low | 1)
        assert observed == bulk_eight(low)
        assert other == bulk_eight(low | 1) == (observed ^ 1)
        assert mapping[state] == (((state << 1) & MASK) | (observed ^ (state & 1)))
    classified = []
    accepted = []
    normalized_count = 0
    boundary_count = 0
    for cycle in cycles:
        for start in sorted(cycle):
            if start & 3 != 2 or start & 127 == 2:
                continue
            normalized_count += 1
            initial = 2 | (start << 7)
            history = list(numbered_rows(initial, 8, DRIVE))
            packed = initial
            for time, cells in enumerate(history):
                assert packed == sum(bit << j for j, bit in enumerate(cells))
                if time < 8:
                    packed = ((packed << 1) | DRIVE[time % 4]) ^ (packed | (packed >> 1))
            difference = (packed ^ 258) & 32767
            record = {"state": start, "period": len(cycle),
                      "period_word": str(prefix(cycle, start, len(cycle))),
                      "boundary_output15": packed & 32767,
                      "first_bad_boundary_cell": (difference & -difference).bit_length() - 1
                      if difference else None}
            if difference:
                classified.append(record)
                continue
            boundary_count += 1
            initial_core = prefix(cycle, start, 40)
            assert initial_core & MASK == start
            first_physical = macro(2 | (initial_core << 7))
            second_physical = macro(first_physical)
            first_layers, first_core = normalize(first_physical)
            second_layers, second_core = normalize(second_physical)
            assert second_layers == 2
            assert (second_core ^ initial_core) & ((1 << 25) - 1) == 0
            changes = [first_layers - 1, second_layers - first_layers]
            in_cap = [initial_core & 16383 in cap_states(), first_core & 16383 in cap_states()]
            record.update(changes=changes, core_prefixes14=[initial_core & 16383, first_core & 16383],
                          in_X=in_cap)
            classified.append(record)
            if changes in ([0, 1], [1, 0]) and not any(in_cap):
                accepted.append((record, cycle))
    witness = None
    rejected_witness = None
    if accepted:
        chosen, cycle = min(accepted, key=lambda item: (item[0]["period"], item[0]["state"]))
        seed = prefix(cycle, chosen["state"], 40)
        original = raw_orbit(seed, 100)
        first_exit = next((k for k, (d, c) in enumerate(original)
                           if d < 0 or c & 16383 in cap_states()), None)
        independent(seed, 100 if first_exit is None else first_exit)
        stop = None if first_exit is None else audit_witness(stopping_witness(seed, 100))
        witness = {"wave": chosen, "finite_seed40": str(seed), "first_game_exit": first_exit,
                   "finite_states": [[d, str(c)] for d, c in original[:(100 if first_exit is None else first_exit) + 1]],
                   "physical_stop": stop}
    elif classified:
        chosen = min((row for row in classified if row["state"] & 16383 not in cap_states()),
                     key=lambda row: (row["period"], row["state"]))
        boundary = chosen["first_bad_boundary_cell"]
        assert boundary is not None
        width = max(7, boundary + 2)
        seed = chosen["state"] & ((1 << width) - 1)
        states = independent(seed, 2)
        assert seed == 14 and [d for d, _ in states] == [0, 0, -1]
        for bit in range(2, seed.bit_length()):
            if seed >> bit & 1:
                modified = seed ^ (1 << bit)
                altered = independent(modified, 2)
                assert normalize(modified)[0] == 0 and altered[-1][0] >= 0
        output = macro(macro(2 | (seed << 7)))
        different = (output ^ 258) & 32767
        assert (different & -different).bit_length() - 1 == boundary
        original = raw_orbit(seed, 100)
        first_exit = next(k for k, (d, c) in enumerate(original)
                          if d < 0 or c & 16383 in cap_states())
        independent(seed, first_exit)
        stop = audit_witness(stopping_witness(seed, 100))
        rejected_witness = {"cycle_phase": chosen, "causal_initial_cells": width,
                            "minimal_finite_seed": seed, "first_game_exit": first_exit,
                            "states_through_exit": [[d, str(c)] for d, c in states],
                            "first_bad_boundary_cell": boundary,
                            "actual_boundary_bit": output >> boundary & 1,
                            "required_boundary_bit": 258 >> boundary & 1,
                            "physical_stop": stop}
    nonreturns = []
    for seed in (3814, 3814 + (1 << 100)):
        states = independent(seed, 2)
        assert normalize(seed)[0] == 0 and seed & 3 == 2
        assert states[2][0] == 1
        assert (states[0][1] ^ states[2][1]) & ((1 << 23) - 1)
        nonreturns.append({"seed": str(seed), "debts": [d for d, _ in states],
                           "initial_prefix23": states[0][1] & ((1 << 23) - 1),
                           "final_prefix23": states[2][1] & ((1 << 23) - 1)})
    encoded = json.dumps(mapping, separators=(",", ":")).encode()
    return {"substance": "certified finite computation; spatial recurrence coverage proved separately",
            "states": SIZE, "independent_numbered_bulk_cones": 2 * SIZE,
            "mapping_sha256": hashlib.sha256(encoded).hexdigest(), "mapping": mapping,
            "spatial_ranks": ranks, "cycles": cycles, "cycle_count": len(cycles),
            "cycle_states": sum(map(len, cycles)), "maximum_spatial_rank": max(ranks),
            "normalized_head01_cycle_states": normalized_count,
            "boundary_matches": boundary_count, "classified": classified,
            "accepted_waves": len(accepted), "witness": witness,
            "rejected_boundary_witness": rejected_witness,
            "finite_nonreturn_cells": max(ranks) + 1, "nonreturn_checks": nonreturns}


if __name__ == "__main__":
    result = audit()
    (HERE / "core-wave-two-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("mapping", "spatial_ranks", "cycles", "classified")}), flush=True)
