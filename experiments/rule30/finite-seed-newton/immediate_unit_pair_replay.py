"""Replay the registered witness against the capture extension and suffix cut."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import assemble, normalize
from positive_child_reduction import eligible
from relay_debt import debt_orbit
from verify import numbered_rows
from zero_parent_reduction import exact_parent
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def numbered_orbit(seed: int, blocks: int, buffer: int) -> tuple[tuple[int, int], ...]:
    states = []
    for time, row in enumerate(numbered_rows(assemble(buffer, seed), 4 * blocks, DRIVE)):
        if time % 4 == 0:
            layers, core = normalize(sum(bit << j for j, bit in enumerate(row)))
            states.append((layers - buffer, core))
    return tuple(states)


def audit() -> dict:
    produced = json.loads((HERE / "immediate-unit-pair-producer.json").read_text())
    seed = produced["seed"]
    assert seed & 3 == 2 and normalize(seed) == (0, seed)
    width = seed.bit_length()
    assert width % 4 == 3 and width <= 71
    observed = debt_orbit(seed, 100)
    stop = next((k for k, (debt, core) in enumerate(observed)
                 if debt < 0 or core & 16383 in cap_states()), None)
    end = stop if stop is not None else 100
    assert numbered_orbit(seed, end, 2) == observed[:end + 1]
    changes = [observed[k + 1][0] - observed[k][0] for k in range(5)]
    matches = [z for z in range(3) if changes[:3 + z] == [1] + [0] * z + [2, 2]]
    assert len(matches) == 1
    zeros = matches[0]
    endpoint = 3 + zeros
    assert stop is None or endpoint < stop
    assert all(debt >= 0 and core & 16383 not in cap_states()
               for debt, core in observed[:endpoint + 1])
    assert observed[endpoint][0] == 5
    assert numbered_orbit(seed, endpoint, 0) == observed[:endpoint + 1]
    evidence = []
    parent = exact_parent(seed, evidence)
    assert parent is None or parent[1] != 0

    start = 2 + zeros
    debt, child = observed[start]
    assert debt == 3
    child_width = child.bit_length()
    assert child_width == width - 13 + 4 * zeros
    allowance = width // 4
    child_allowance = child_width // 4
    spent = sum(change == 1 for change in changes[:start])
    assert spent == 1 and spent + child_allowance <= allowance
    assert child_width < width and child & 3 == 2
    assert all(d >= debt for d, _ in observed[start:endpoint + 1])
    shifted = debt_orbit(child, endpoint - start)
    assert shifted == tuple((d - debt, v) for d, v in observed[start:endpoint + 1])
    assert numbered_orbit(child, endpoint - start, 2) == shifted
    assert not eligible(width, 0, 1)
    last_admissible = stop - 1 if stop is not None else 100
    units = 0
    budget_failure = None
    for k in range(1, last_admissible + 1):
        units += observed[k][0] - observed[k - 1][0] == 1
        if units > allowance and budget_failure is None:
            budget_failure = k
    cylinder = None
    if stop is not None and observed[stop][1] & 16383 in cap_states():
        guard = max(max(18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(observed[:stop])),
                    14 + 7 * observed[stop][0] + 4 * stop)
        assert guard >= width
        extensions = []
        for position in (guard, guard + 20):
            extended_seed = seed | (1 << position)
            extended = debt_orbit(extended_seed, stop)
            assert numbered_orbit(extended_seed, stop, 2) == extended
            assert [d for d, _ in extended] == [d for d, _ in observed[:stop + 1]]
            assert all(v & ((1 << 18) - 1) == observed[k][1] & ((1 << 18) - 1)
                       for k, (_, v) in enumerate(extended[:-1]))
            assert extended[-1][1] & 16383 == observed[stop][1] & 16383
            assert all(v & 16383 not in cap_states() for _, v in extended[:-1])
            assert extended[-1][1] & 16383 in cap_states()
            extensions.append({"added_bit": position, "seed": extended_seed,
                               "initial_width": extended_seed.bit_length(),
                               "first_X": stop, "final_core": extended[-1][1]})
        cylinder = {"guard_cells": guard, "sigma": 0, "first_X": stop,
                    "statement": "every finite v congruent to seed modulo 2^guard_cells captures first at first_X",
                    "extensions": extensions}
    return {"substance": "certified finite replay; numeric minimization is a producer result",
            "seed": seed, "width": width, "zero_gap": zeros, "word_endpoint": endpoint,
            "capture_indicator_at_claimed_endpoint": 0,
            "first_game_exit": stop,
            "exit_kind": ("X" if observed[end][1] & 16383 in cap_states() else "negative")
            if stop is not None else "uncaptured_horizon",
            "admissible_units": units, "unit_allowance": allowance,
            "first_unit_budget_failure": budget_failure,
            "death_cylinder": cylinder,
            "exact_parent": None if parent is None else list(parent), "inverse_cases": evidence,
            "suffix_cut": {"start": start, "endpoint": endpoint, "child": child,
                           "child_width": child_width, "debt_level": debt, "spent_units": spent,
                           "child_allowance": child_allowance, "width_drop": width - child_width,
                           "first_restoration_reduction_applies": False},
            "orbit": [list(state) for state in observed[:end + 1]]}


if __name__ == "__main__":
    report = audit()
    (HERE / "immediate-unit-pair-verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("seed", "width", "zero_gap", "word_endpoint",
                      "first_game_exit", "exit_kind", "admissible_units", "unit_allowance",
                      "first_unit_budget_failure", "exact_parent", "suffix_cut")}))
    print(json.dumps(report["death_cylinder"]))
    print(json.dumps(report["orbit"][:report["word_endpoint"] + 1]))
