"""Check one-bit unit-count capacity on jointly admissible finite histories."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import cap_states, stopping_witness


HERE = Path(__file__).resolve().parent


def unit_counts(states: tuple) -> list[int]:
    counts = [0]
    for before, after in zip(states, states[1:]):
        counts.append(counts[-1] + int(after[0] - before[0] == 1))
    return counts


def predicate(base: int, added_bit: int, endpoint: int) -> bool:
    if base >> added_bit & 1:
        return False
    caps = cap_states()
    rows = (base, base | (1 << added_bit))
    if any(row & 3 != 2 or normalize(row)[0] for row in rows):
        return False
    histories = [raw_orbit(row, endpoint) for row in rows]
    if not all(d >= 0 and c & 16383 not in caps for history in histories for d, c in history):
        return False
    return unit_counts(histories[1])[-1] - unit_counts(histories[0])[-1] > 1


def observation_guard(seed: int, states: tuple) -> int:
    return max(seed.bit_length(), 7 * normalize(seed)[0] + 7,
               *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(states)],
               *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(states[:-1])])


def audit() -> dict:
    decision = json.loads((HERE / "joint-unit-capacity-decision.json").read_text())
    base = decision["rows"][0]["seed"]
    added_bit, endpoint = decision["added_bit"], decision["endpoint"]
    assert predicate(base, added_bit, endpoint)
    while True:
        for bit in range(base.bit_length() - 1, 1, -1):
            if base >> bit & 1 and predicate(base ^ (1 << bit), added_bit, endpoint):
                base ^= 1 << bit
                break
        else:
            break
    child = base | (1 << added_bit)
    histories = [independent(row, endpoint) for row in (base, child)]
    counts = [unit_counts(states) for states in histories]
    differences = [q - p for p, q in zip(*counts)]
    first = next(k for k, value in enumerate(differences) if value > 1)
    guard = max(observation_guard(row, states) for row, states in zip((base, child), histories))
    irreducible = []
    for bit in range(base.bit_length() - 1, 1, -1):
        if not (base >> bit & 1):
            continue
        changed = base ^ (1 << bit)
        assert not predicate(changed, added_bit, endpoint)
        observations = []
        for row in (changed, changed | (1 << added_bit)):
            states = independent(row, endpoint)
            guard = max(guard, observation_guard(row, states))
            observations.append({"seed": row, "initial_sigma": normalize(row)[0],
                                 "states": [[d, str(c)] for d, c in states],
                                 "units": unit_counts(states)})
        irreducible.append({"removed_common_bit": bit, "rows": observations})
    exits = []
    full_histories = []
    shared_tail_guard = guard
    caps = cap_states()
    for row in (base, child):
        full = raw_orbit(row, 100)
        first_exit = next((k for k, (d, c) in enumerate(full)
                           if d < 0 or c & 16383 in caps), None)
        checked = independent(row, 100 if first_exit is None else first_exit)
        full_histories.append(checked)
        guard = max(guard, observation_guard(row, checked))
        shared_tail_guard = max(shared_tail_guard, observation_guard(row, checked[:8]),
                                *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(checked)])
        stop = None
        if first_exit is not None:
            stop = audit_witness(stopping_witness(row, 100))
            assert first_exit == stop["stop"] + int(stop["stop_kind"] == "rise")
            guard = max(guard, stop["initial_guard"])
            shared_tail_guard = max(shared_tail_guard, stop["initial_guard"])
        exits.append({"seed": row, "first_game_exit": first_exit, "physical_stop": stop,
                      "states_through_exit": [[d, str(c)] for d, c in checked]})
    assert (base, child, added_bit, first) == (33546, 33674, 7, 2)
    shared_units7 = [unit_counts(states[:8])[-1] for states in full_histories]
    assert shared_units7 == [0, 3]
    assert all(d >= 0 and c & 16383 not in caps for states in full_histories for d, c in states[:8])
    intervals = [[full_histories[1][k][0], full_histories[1][k + 1][0]] for k in (1, 6)]
    assert intervals == [[1, 2], [1, 2]]
    return {"substance": "certified finite counterexample to jointly admissible one-bit capacity184",
            "base": base, "child": child, "added_bit": added_bit,
            "initial_sigmas": [normalize(row)[0] for row in (base, child)],
            "initial_ones": [row.bit_count() for row in (base, child)],
            "endpoint": endpoint, "first_violated_endpoint": first,
            "first_violated_source": first - 1,
            "early_states": [[[d, str(c)] for d, c in states] for states in histories],
            "unit_counts": counts, "unit_count_differences": differences,
            "one_bit_credit": [1 - value for value in differences],
            "irreducible_common_deletions": irreducible,
            "minimality": "no common nonhead one deletion retains the fixed-bit fixed-endpoint violation",
            "original_exits": exits, "historical_guard": guard,
            "shared_tail_guard": shared_tail_guard,
            "joint_unit_counts_at7": shared_units7,
            "repeated_unit_intervals_at_sources1_and6": intervals,
            "constant_capacity_range_killed": "C<3",
            "scope": "one-bit Lipschitz law on jointly admissible normalized head01 histories; arbitrary added position"}


if __name__ == "__main__":
    result = audit()
    (HERE / "joint-unit-capacity-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("irreducible_common_deletions", "original_exits")}), flush=True)
