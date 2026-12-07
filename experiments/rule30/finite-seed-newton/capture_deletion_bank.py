"""Check the registered failure of payment by captured one-deletion probes."""

from __future__ import annotations

import json
from pathlib import Path

from defect_rank import normalize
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
    captured = sum(raw_orbit(seed ^ (1 << j), endpoint)[-1][1] & 16383 in caps
                   for j in range(seed.bit_length()) if seed >> j & 1)
    return captured < units


def audit() -> dict:
    decision = json.loads((HERE / "capture-deletion-bank-decision.json").read_text())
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
    probes = []
    captured = [set() for _ in range(endpoint + 1)]
    guard = max(seed.bit_length(), 7,
                *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(original)],
                *[18 + 7 * d + 4 * k for k, (d, _) in enumerate(original[:-1])])
    irreducible = []
    for bit in range(seed.bit_length()):
        if not (seed >> bit & 1):
            continue
        modified = seed ^ (1 << bit)
        states = independent(modified, endpoint)
        sigma = normalize(modified)[0]
        flags = [c & 16383 in caps for d, c in states]
        assert flags == sorted(flags)
        for k, flag in enumerate(flags):
            if flag:
                captured[k].add(bit)
        guard = max(guard, 7 * sigma + 7,
                    *[14 + 7 * d + 4 * k for k, (d, _) in enumerate(states)])
        probes.append({"removed_bit": bit, "seed": modified, "initial_sigma": sigma,
                       "states": [[d, str(c)] for d, c in states], "in_X": flags})
        if bit != 1:
            assert not predicate(modified, endpoint)
            irreducible.append({"removed_bit": bit, "candidate": modified,
                                "initial_sigma": sigma})
    units = [0]
    for k in range(endpoint):
        units.append(units[-1] + int(original[k + 1][0] - original[k][0] == 1))
    first = next(k for k in range(1, endpoint + 1) if len(captured[k]) < units[k])
    before = len(captured[first - 1]) - units[first - 1]
    after = len(captured[first]) - units[first]
    assert (before, after) == (0, -1)
    assert captured[first] == captured[first - 1]
    history = analyze(seed, 100)
    first_exit = history["first_game_exit"]
    full_original = independent(seed, 100 if first_exit is None else first_exit)
    stop = None
    if first_exit is not None:
        stop = audit_witness(stopping_witness(seed, 100))
        guard = max(guard, stop["initial_guard"])
    return {"substance": "certified finite counterexample to capture-only payment180",
            "producer_seed": producer, "minimized_seed": seed, "endpoint": endpoint,
            "first_violated_endpoint": first, "first_violated_source": first - 1,
            "original_states": [[d, str(c)] for d, c in original],
            "unit_counts": units, "captured_columns": [sorted(x) for x in captured],
            "newly_captured_columns": sorted(captured[first] - captured[first - 1]),
            "credit_before": before, "credit_after": after, "deletion_worlds": probes,
            "irreducible_deletions": irreducible,
            "minimality": "no normalized head01 one deletion retains the fixed-endpoint violation",
            "first_game_exit": first_exit,
            "original_states_through_exit": [[d, str(c)] for d, c in full_original],
            "physical_stop": stop, "historical_guard": guard}


if __name__ == "__main__":
    result = audit()
    (HERE / "capture-deletion-bank-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result), flush=True)
