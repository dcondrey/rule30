"""Check the registered failure of one observed probe exit per unit."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
from one_buffer_head import first_hall_failure
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from zero_suffix import cap_states, stopping_witness


HERE = Path(__file__).resolve().parent


def predicate(seed: int, endpoint: int) -> bool:
    if seed & 3 != 2 or normalize(seed)[0]:
        return False
    caps = cap_states()
    original = raw_orbit(seed, endpoint)
    if not all(d >= 0 and c & 16383 not in caps for d, c in original):
        return False
    if original[-1][0] - original[-2][0] != 1:
        return False
    units = sum(original[k + 1][0] - original[k][0] == 1 for k in range(endpoint))
    exits = sum(any(d < 0 or c & 16383 in caps for d, c in raw_orbit(seed ^ (1 << j), endpoint))
                for j in range(seed.bit_length()) if seed >> j & 1)
    return exits < units


def audit() -> dict:
    decision = json.loads((HERE / "probe-exit-bank-decision.json").read_text())
    producer, endpoint = min((int(row["seed"]), row["endpoint"]) for row in decision["failures"])
    seed = producer
    while True:
        for bit in range(seed.bit_length() - 1, 1, -1):
            if seed >> bit & 1 and predicate(seed ^ (1 << bit), endpoint):
                seed ^= 1 << bit
                break
        else:
            break
    assert predicate(seed, endpoint)
    caps = cap_states()
    original = independent(seed, endpoint)
    sources = [k for k in range(endpoint) if original[k + 1][0] - original[k][0] == 1]
    graph = {k: [] for k in sources}
    exited = [set() for _ in range(endpoint + 1)]
    probes = []
    irreducible = []
    guard = max(seed.bit_length(), 7,
                *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(original)],
                *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(original[:-1])])
    for bit in range(seed.bit_length()):
        if not (seed >> bit & 1):
            continue
        modified = seed ^ (1 << bit)
        states = independent(modified, endpoint)
        sigma = normalize(modified)[0]
        first = next((k for k, (d, c) in enumerate(states) if d < 0 or c & 16383 in caps), None)
        if first is not None:
            for k in range(first, endpoint + 1):
                exited[k].add(bit)
        guard = max(guard, 7 * sigma + 7,
                    *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(states)])
        for k in sources:
            if states[k + 1][0] - states[k][0] != 1:
                graph[k].append(bit)
        probes.append({"removed_bit": bit, "seed": modified, "initial_sigma": sigma,
                       "states": [[d, str(c)] for d, c in states], "first_exit": first})
        if bit != 1:
            assert not predicate(modified, endpoint)
            irreducible.append({"removed_bit": bit, "candidate": modified,
                                "initial_sigma": sigma})
    units = [0]
    for k in range(endpoint):
        units.append(units[-1] + int(original[k + 1][0] - original[k][0] == 1))
    first = next(k for k in range(1, endpoint + 1) if len(exited[k]) < units[k])
    before = len(exited[first - 1]) - units[first - 1]
    after = len(exited[first]) - units[first]
    assert (before, after) == (0, -1)
    assert exited[first] == exited[first - 1]
    history = analyze(seed, 100)
    first_exit = history["first_game_exit"]
    full_original = independent(seed, 100 if first_exit is None else first_exit)
    stop = None
    if first_exit is not None:
        stop = audit_witness(stopping_witness(seed, 100))
        guard = max(guard, stop["initial_guard"])
    hall_failure = first_hall_failure(graph)
    return {"substance": "certified finite counterexample to first-exit payment181",
            "producer_seed": producer, "minimized_seed": seed, "endpoint": endpoint,
            "first_violated_endpoint": first, "first_violated_source": first - 1,
            "original_states": [[d, str(c)] for d, c in original],
            "unit_counts": units, "exit_columns": [sorted(x) for x in exited],
            "newly_exited_columns": sorted(exited[first] - exited[first - 1]),
            "credit_before": before, "credit_after": after, "deletion_worlds": probes,
            "irreducible_deletions": irreducible,
            "minimality": "no normalized head01 one deletion retains the fixed-endpoint violation",
            "unit_neighbor_rows": graph, "hall_failure": hall_failure,
            "first_game_exit": first_exit,
            "original_states_through_exit": [[d, str(c)] for d, c in full_original],
            "physical_stop": stop, "historical_guard": guard}


if __name__ == "__main__":
    result = audit()
    (HERE / "probe-exit-bank-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)
