"""Check and minimize the registered head-one witness falsifier."""

from __future__ import annotations

from functools import cache
import json
from pathlib import Path

from defect_rank import normalize
from raw_parent_reduction import raw_orbit
from support_stop_cylinders import audit_witness
from unit_deletion_signature import analyze, independent
from zero_suffix import cap_states, stopping_witness


HERE = Path(__file__).resolve().parent


@cache
def predicate(seed: int, source: int) -> bool:
    if seed & 3 != 2:
        return False
    states = raw_orbit(seed, source + 1)
    if not all(debt >= 0 and core & 16383 not in cap_states() for debt, core in states):
        return False
    if states[-1][0] - states[-2][0] != 1:
        return False
    probe = raw_orbit(seed ^ 2, source + 1)
    return probe[-1][0] - probe[-2][0] == 1


def audit() -> dict:
    saved = json.loads((HERE / "unit-deletion-signature-verification.json").read_text())
    failures = []
    for case in saved["failed_sources"]:
        assert case["raw_row"] & 3 == 2 and case["initial_one_indices"][0] == 1
        for source, mask in zip(case["unit_source_indices"], case["signatures"]):
            if mask & 1 == 0:
                failures.append((case["raw_row"], source, case["registered_horizon"]))
    assert failures
    original, source, horizon = min(failures)
    assert predicate(original, source)
    independent(original, source + 1)
    independent(original ^ 2, source + 1)
    seed = original
    removed = []
    while True:
        for bit in range(seed.bit_length() - 1, 1, -1):
            if seed >> bit & 1 and predicate(seed ^ (1 << bit), source):
                removed.append({"before": seed, "removed_bit": bit})
                seed ^= 1 << bit
                break
        else:
            break
    original_states = independent(seed, source + 1)
    probe_states = independent(seed ^ 2, source + 1)
    overlaps = [k for k in range(source + 1)
                if original_states[k + 1][0] - original_states[k][0] == 1
                and probe_states[k + 1][0] - probe_states[k][0] == 1]
    assert overlaps
    first = overlaps[0]
    neighbors = []
    for bit in range(seed.bit_length()):
        if seed >> bit & 1:
            states = independent(seed ^ (1 << bit), first + 1)
            if states[-1][0] - states[-2][0] != 1:
                neighbors.append(bit)
    irreducible = []
    for bit in range(seed.bit_length() - 1, 1, -1):
        if seed >> bit & 1:
            candidate = seed ^ (1 << bit)
            states = independent(candidate, source + 1)
            assert states == raw_orbit(candidate, source + 1)
            assert not predicate(candidate, source)
            irreducible.append({"removed_bit": bit, "candidate": candidate})
    history = analyze(seed, horizon)
    exit_endpoint = history["first_game_exit"]
    assert exit_endpoint is not None
    full_states = independent(seed, exit_endpoint)
    witness = stopping_witness(seed, horizon)
    stop = audit_witness(witness)
    assert exit_endpoint == witness.block + int(witness.kind == "rise")
    guard = max(seed.bit_length(), stop["initial_guard"],
                7 * normalize(seed)[0] + 7, 7 * normalize(seed ^ 2)[0] + 7,
                *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(original_states[:-1])],
                *[18 + 7 * debt + 4 * k for k, (debt, _) in enumerate(probe_states[:-1])],
                *[14 + 7 * debt + 4 * k for k, (debt, _) in enumerate(original_states)])
    fixed_supports = []
    for fixed_seed in (358, 81034):
        states = independent(fixed_seed, 1)
        assert fixed_seed & 3 == 2 and normalize(fixed_seed)[0] == 0
        assert states[1][0] - states[0][0] == 1
        assert all(d >= 0 and c & 16383 not in cap_states() for d, c in states)
        fixed_supports.append({j for j in range(fixed_seed.bit_length()) if fixed_seed >> j & 1})
    intersection = sorted(set.intersection(*fixed_supports))
    assert intersection == [1]
    return {"substance": "certified finite counterexample to HEAD-ONE-NEIGHBOR; finite-tail implication proved separately",
            "saved_source": original, "registered_unit_source": source,
            "registered_horizon": horizon, "minimized_seed": seed,
            "minimality": "no nonhead one deletion retains the registered source coincidence",
            "removed_during_minimization": removed,
            "irreducible_deletions": irreducible,
            "sigma": normalize(seed)[0], "probe_sigma": normalize(seed ^ 2)[0],
            "probe_initial_row": seed ^ 2, "first_failed_unit_source": first,
            "coincident_unit_sources_through_registered_source": overlaps,
            "original_unit_sources": history["unit_source_indices"],
            "neighbors_at_first_failure": neighbors,
            "fixed_position_seed_supports": [sorted(support) for support in fixed_supports],
            "fixed_position_support_intersection": intersection,
            "original_states_through_registered_endpoint": [[d, str(c)] for d, c in original_states],
            "head_deleted_states_through_registered_endpoint": [[d, str(c)] for d, c in probe_states],
            "original_debts_through_exit": [d for d, c in full_states],
            "first_game_exit": exit_endpoint, "physical_stop": stop,
            "historical_guard": guard}


if __name__ == "__main__":
    result = audit()
    (HERE / "head-one-neighbor-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: value for key, value in result.items() if "states" not in key}), flush=True)
