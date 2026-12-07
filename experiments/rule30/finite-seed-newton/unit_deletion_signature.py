"""Refute independent unit signatures using complete finite counterfactual rows."""

from __future__ import annotations

from functools import cache
import json
from pathlib import Path

from defect_rank import assemble, normalize
from raw_parent_reduction import raw_orbit
from surplus_ancestry import ROWS
from verify import numbered_rows
from zero_suffix import DRIVE, cap_states


HERE = Path(__file__).resolve().parent


def ranks(vectors: list[int]) -> list[int]:
    basis = {}
    result = []
    for vector in vectors:
        residual = vector
        while residual:
            pivot = residual.bit_length() - 1
            if pivot not in basis:
                basis[pivot] = residual
                break
            residual ^= basis[pivot]
        result.append(len(basis))
    return result


@cache
def analyze(row: int, limit: int) -> dict:
    states = raw_orbit(row, limit)
    stop = next((k for k, (debt, core) in enumerate(states)
                 if debt < 0 or core & 16383 in cap_states()), None)
    last = limit if stop is None else stop - 1
    ones = [j for j in range(row.bit_length()) if row >> j & 1]
    events = [k for k in range(last) if states[k + 1][0] - states[k][0] == 1]
    flips = {j: raw_orbit(row ^ (1 << j), events[-1] + 1) for j in ones} if events else {}
    vectors = [sum(int(flips[j][k + 1][0] - flips[j][k][0] != 1) << column
                   for column, j in enumerate(ones)) for k in events]
    prefix_ranks = ranks(vectors)
    first = next((index for index, rank in enumerate(prefix_ranks) if rank < index + 1), None)
    return {"raw_row": row, "sigma": normalize(row)[0], "initial_one_indices": ones,
            "unit_source_indices": events, "signatures": vectors, "ranks": prefix_ranks,
            "first_dependent_unit": first,
            "first_failed_endpoint": None if first is None else events[first] + 1,
            "first_game_exit": stop, "registered_horizon": limit}


@cache
def independent(row: int, blocks: int) -> tuple:
    sigma, core = normalize(row)
    extra = blocks + 1
    result = []
    for time, cells in enumerate(numbered_rows(assemble(extra + sigma, core), 4 * blocks, DRIVE)):
        if time % 4:
            continue
        count, current = normalize(sum(bit << j for j, bit in enumerate(cells)))
        assert count > 0
        result.append((count - extra, current))
    observed = tuple(result)
    assert observed == raw_orbit(row, blocks)
    return observed


def checked_failure(row: int, limit: int) -> dict:
    report = analyze(row, limit)
    fail = report["first_failed_endpoint"]
    stop = report["first_game_exit"]
    assert fail is not None and stop is not None and fail < stop
    assert row & 3 == 2
    states = independent(row, stop)
    assert all(debt >= 0 and core & 16383 not in cap_states() for debt, core in states[:fail + 1])
    guard = max(row.bit_length(), 7 * normalize(row)[0] + 7,
                max(18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(states[:-1])),
                max(14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(states)))
    events = [k for k in report["unit_source_indices"] if k < fail]
    deletions = []
    vectors = [0] * len(events)
    for column, j in enumerate(report["initial_one_indices"]):
        modified = row ^ (1 << j)
        altered = independent(modified, fail)
        guard = max(guard, 7 * normalize(modified)[0] + 7,
                    max(18 + 7 * debt + 4 * k
                        for k, (debt, _) in enumerate(altered[:-1])))
        changes = [altered[k + 1][0] - altered[k][0] for k in events]
        for i, change in enumerate(changes):
            vectors[i] |= int(change != 1) << column
        deletions.append({"initial_one_index": j, "modified_raw_row": modified,
                          "modified_sigma": normalize(modified)[0],
                          "changes_at_unit_indices": changes})
    assert vectors == report["signatures"][:len(events)]
    prefix_ranks = ranks(vectors)
    assert all(rank == i + 1 for i, rank in enumerate(prefix_ranks[:-1]))
    assert prefix_ranks[-1] < len(events)
    return {**report, "checked_signatures": vectors, "checked_rank": prefix_ranks[-1],
            "checked_unit_count": len(events), "historical_guard": guard,
            "source_states_through_exit": [list(state) for state in states],
            "deletions": deletions,
            "exit_kind": "negative" if states[-1][0] < 0 else "X",
            "unit_intervals": [[states[k][0], states[k + 1][0]] for k in events]}


def head_submasks(row: int, normalized: bool) -> list[int]:
    result = []
    sub = row
    while True:
        if sub & 3 == 2 and (not normalized or normalize(sub)[0] == 0):
            result.append(sub)
        if sub == 0:
            break
        sub = (sub - 1) & row
    return sorted(result)


def checked_control_cube(row: int, events: list[int]) -> dict:
    blocks = max(events) + 1
    cases = []
    guard = 0
    sub = row
    while True:
        states = independent(sub, blocks)
        sigma = normalize(sub)[0]
        guard = max(guard, 7 * sigma + 7,
                    max(18 + 7 * debt + 4 * k
                        for k, (debt, _) in enumerate(states[:-1])))
        values = [int(states[k + 1][0] - states[k][0] == 1) for k in events]
        assert values == [int(sub == row)] * len(events)
        cases.append({"submask": sub, "sigma": sigma, "unit_indicators": values})
        if sub == 0:
            break
        sub = (sub - 1) & row
    return {"source": row, "unit_source_indices": events, "cases": sorted(cases, key=lambda x: x["submask"]),
            "counterfactual_guard": guard, "image": [[0] * len(events), [1] * len(events)]}


def audit() -> dict:
    scans = [analyze(row, 100) for row in sorted(ROWS)]
    failures = [case for case in scans if case["first_failed_endpoint"] is not None]
    raw = failures[0]
    normalized = next(case for case in failures if case["sigma"] == 0)
    retained = []
    minimizations = []
    for original, norm in ((raw, False), (normalized, True)):
        limit = original["first_game_exit"] if not norm else 100
        candidates = [analyze(row, limit) for row in head_submasks(original["raw_row"], norm)]
        minimum = next(case for case in candidates if case["first_failed_endpoint"] is not None)
        for case in candidates:
            stop = case["first_game_exit"]
            if stop is not None:
                independent(case["raw_row"], stop)
        minimizations.append({"original_row": original["raw_row"], "normalized_domain": norm,
                              "minimum_failing_submask": minimum["raw_row"],
                              "candidates": candidates})
        retained.append(checked_failure(minimum["raw_row"], limit))
    if normalized["raw_row"] not in [case["raw_row"] for case in retained]:
        retained.append(checked_failure(normalized["raw_row"], 100))

    by_row = {case["raw_row"]: case for case in retained}
    control_cubes = []
    for row in (1154, 4386):
        witness = by_row[row]
        cube = checked_control_cube(row, witness["unit_source_indices"])
        assert cube["counterfactual_guard"] <= witness["historical_guard"]
        control_cubes.append(cube)

    extensions = []
    for witness in retained:
        row, guard, stop = witness["raw_row"], witness["historical_guard"], witness["first_game_exit"]
        for bit in (guard, guard + 20):
            extended = row | (1 << bit)
            checked = checked_failure(extended, stop)
            assert checked["first_game_exit"] == stop
            assert checked["exit_kind"] == witness["exit_kind"]
            assert checked["first_failed_endpoint"] == witness["first_failed_endpoint"]
            assert checked["unit_source_indices"] == witness["unit_source_indices"]
            assert checked["checked_signatures"] == witness["checked_signatures"]
            assert checked["deletions"][-1]["changes_at_unit_indices"] == [1] * witness["checked_unit_count"]
            extensions.append({"source": row, "added_bit": bit, "extended_raw_row": extended,
                               "first_failed_endpoint": checked["first_failed_endpoint"],
                               "first_game_exit": stop, "rank": checked["checked_rank"]})
    return {"substance": "certified finite computation; cylinder implication proved separately",
            "source_count": len(scans), "failed_sources": failures,
            "least_raw_source": raw["raw_row"], "least_normalized_source": normalized["raw_row"],
            "minimizations": minimizations, "witnesses": retained, "extensions": extensions,
            "control_cubes": control_cubes}


if __name__ == "__main__":
    report = audit()
    (HERE / "unit-deletion-signature-verification.json").write_text(
        json.dumps(report, indent=2) + "\n")
    print(json.dumps({"failed_sources": len(report["failed_sources"]),
                      "least_raw_source": report["least_raw_source"],
                      "least_normalized_source": report["least_normalized_source"],
                      "witnesses": [{key: case[key] for key in
                          ("raw_row", "initial_one_indices", "unit_source_indices", "signatures",
                           "first_failed_endpoint", "first_game_exit", "historical_guard",
                           "checked_rank", "checked_unit_count", "exit_kind")}
                          for case in report["witnesses"]]}))
