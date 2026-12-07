from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import (CAP_PATH, DRIVE, cells, check_caps_and_relays,
                             check_closed_prefix, finite_step, full_step,
                             integer, inverse_columns, local, reject)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def fault_formula(e):
    a = e[1]
    b, c, d, f = [e[i] ^ e[i + 1] for i in range(1, 5)]
    return 1 ^ (f & (1 ^ c)) ^ (b & d & (c ^ f)) ^ (a & ((b & c) ^ (d & (1 ^ b ^ (c & f)))))


def proposed_iteration(e):
    xs = [e[i] ^ e[i + 1] for i in range(5, 0, -1)]
    xs = [local(*xs[i:i + 3]) for i in range(3)]
    return 1 ^ local(*xs)


def check_spatial(data):
    assert data["drive"] == list(DRIVE)
    truth = data["depth_21_truth_table"]
    assert len(truth) == 128
    masks = data["anchor_difference_anf_masks"]
    assert data["anchor_difference_variables"] == ["e1", "d1", "d2", "d3", "d4"]
    failures, sensitive = [], []
    for word in range(128):
        e = cells(word, 7)
        actual = inverse_columns(e, 21)[21][3]
        assert truth[word] == actual == fault_formula(e)
        variables = [e[1]] + [e[i] ^ e[i + 1] for i in range(1, 5)]
        computed = 0
        for mask in masks:
            term = 1
            for i, bit in enumerate(variables):
                if mask >> i & 1:
                    term &= bit
            computed ^= term
        assert computed == actual
        if proposed_iteration(e) != actual:
            failures.append(word)
        if truth[word] != truth[word ^ 127]:
            sensitive.append(word)
    essential = [i for i in range(7) if any(truth[w] != truth[w ^ (1 << i)] for w in range(128))]
    assert essential == [1, 2, 3, 4, 5]
    assert failures and sensitive
    return {"inverse_cone_assignments": 128, "failed_iteration_assignments": len(failures),
            "absolute_e_sensitive_assignments": len(sensitive), "essential_e_indices": essential}


def check_legal(case):
    seed = case["seed"]
    assert type(seed) is int and 0 < seed < 128 and seed & 3
    assert case["singleton_origin"] is False and case["infinite_center_compatibility"] is False
    rows = [int(value, 16) for value in case["right_rows_hex"]]
    assert rows[0] == seed and len(rows) % 4 == 1 and 29 <= len(rows) <= 257
    xs = cells(seed, seed.bit_length())
    for t, saved in enumerate(rows):
        assert integer(xs) == saved
        if t < len(rows) - 1:
            xs = finite_step(xs, DRIVE[t % 4])
    heads = [value & 1 for value in rows[::4]]
    assert case["e"] == heads and all(value & 3 for value in rows[::4])
    assert case["phase_3_depth_21"] == inverse_columns(heads[:8], 28)[21][3]
    assert case["phase_3_depth_21"] == fault_formula(heads)
    assert case["candidate_phase_3_depth_21"] == proposed_iteration(heads)
    cap = case["capture"]
    assert type(cap["block"]) is int and 0 <= cap["block"] <= 64
    assert rows[4 * cap["block"]] == int(cap["row"])
    check_closed_prefix(int(cap["row"]), cap["closed_prefix"])
    full = case["full_completion"]
    assert full["initial_low_position"] == -28 and full["initial_length"] == 29 + seed.bit_length()
    assert full["center_matches_through"] == 28
    history = [int(value, 16) for value in full["rows_hex"]]
    assert len(history) == 29 and history[0] >> 29 == seed
    xs = cells(history[0], full["initial_length"])
    for t, saved in enumerate(history):
        assert integer(xs) == saved
        assert xs[28 + t] == DRIVE[t % 4]
        assert saved >> (29 + t) == rows[t]
        if t < 28:
            padded = [0, 0] + xs + [0, 0]
            xs = [local(*padded[i:i + 3]) for i in range(len(xs) + 2)]
    assert (history[3] >> 10) & 1 == case["phase_3_depth_21"]
    return {"seed": seed, "inverse_bit": case["phase_3_depth_21"],
            "candidate_bit": case["candidate_phase_3_depth_21"],
            "capture_block": cap["block"], "full_completion_rows": len(history)}


def check_pair(data):
    assert data["same_finite_difference_pair"] == [38, 59]
    by_seed = {case["seed"]: case for case in data["legal_cases"]}
    first, second = by_seed[38], by_seed[59]
    assert first["e"][:7] == [1 ^ bit for bit in second["e"][:7]]
    assert first["phase_3_depth_21"] != second["phase_3_depth_21"]
    pattern = first["capture"]["closed_prefix"]["mask"]
    assert pattern in ("01", "11")
    extended = first["e"] + [int(pattern[0])] * (len(second["e"]) - len(first["e"]))
    failure = next(k for k, (a, b) in enumerate(zip(extended, second["e"])) if a == b)
    assert data["first_complement_failure_block"] == failure == 11
    return {"same_first_six_differences": [0, 0, 0, 1, 0, 0],
            "different_inverse_bits": [first["phase_3_depth_21"], second["phase_3_depth_21"]],
            "all_time_complement_claim_rejected_at_block": failure}


def response_bit(e, onset, t):
    relative = t - onset
    return e[relative // 4] if relative % 4 == 0 else int(relative % 4 == 1)


def check_window(case):
    T, a = case["onset"], case["first_block"]
    assert type(T) is int and 0 <= T <= 20 and type(a) is int and a >= 0
    assert case["infinite_center_compatibility"] is False
    assert case["response_kind"] == "Synthetic A0 inverse-cone control; not an actual singleton right response"
    saved = [int(value, 16) for value in case["singleton_origin_rows_hex"]]
    assert len(saved) == T + 1 and saved[0] == 1
    for t in range(T):
        assert saved[t + 1] == full_step(saved[t], t)
    C = (T + 7) // 4
    b, t0 = 2 * a + C, T + 4 * a
    U, m = 2 * t0 + 8, t0 + 4
    assert (case["entry_deadline"], case["last_required_block"]) == (C, b)
    assert (case["response_onset"], case["center_horizon"], case["inverse_depth"]) == (t0, U, m)
    e = case["e"]
    assert e[a:b + 1] == [case["constant_e"]] * (b - a + 1)
    for t in range(t0, 2 * t0 + 4):
        assert response_bit(e, T, t) == response_bit(e, T, t + 4)
    columns = inverse_columns(e, m)
    compared = [columns[m][4 * a], columns[m][4 * a + 4]]
    assert compared == case["equal_inverse_edge_bits"] and compared[0] == compared[1]
    shortened = case["short_interval_e"]
    assert shortened[a:b] == [case["constant_e"]] * (b - a)
    failing = case["short_interval_failure_time"]
    assert failing == T + 4 * (b - 1) and t0 <= failing <= 2 * t0 + 3
    assert response_bit(shortened, T, failing) != response_bit(shortened, T, failing + 4)
    actual, mismatch = saved[-1], None
    for t in range(T, U + 1):
        if (actual >> t) & 1 != DRIVE[(t - T) % 4]:
            mismatch = t
            break
        actual = full_step(actual, t)
    assert mismatch is not None
    return {"onset": T, "first_block": a, "required_last_block": b,
            "inverse_edge_bits": compared, "actual_first_mismatch": mismatch}


def main():
    data = json.loads((HERE / "origin_events.json").read_text())
    assert data["all_onset_exclusion_proved"] is False
    for name, expected in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    spatial = check_spatial(data)
    check_caps_and_relays()
    legal = [check_legal(case) for case in data["legal_cases"]]
    pair = check_pair(data)
    windows = [check_window(case) for case in data["window_cases"]]
    negatives = []

    def reject_named(name, checker, malformed):
        reject(checker, malformed)
        negatives.append(name)

    bad = copy.deepcopy(data)
    bad["depth_21_truth_table"][2] ^= 1
    reject_named("altered spatial output", check_spatial, bad)
    bad = copy.deepcopy(data)
    bad["anchor_difference_anf_masks"].remove(7)
    reject_named("discarded absolute-e term", check_spatial, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["right_rows_hex"][4] = hex(int(bad["right_rows_hex"][4], 16) ^ 1)
    reject_named("altered legally evolved tail", check_legal, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["full_completion"]["rows_hex"][3] = hex(int(bad["full_completion"]["rows_hex"][3], 16) ^ (1 << 10))
    reject_named("altered full-row inverse witness", check_legal, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["capture"]["row"] = str(int(bad["capture"]["row"]) ^ 1)
    reject_named("forged cap capture", check_legal, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["infinite_center_compatibility"] = True
    reject_named("finite nonsingleton witness promoted to infinite compatibility", check_legal, bad)
    bad = copy.deepcopy(data)
    bad["first_complement_failure_block"] = 12
    reject_named("false all-time difference extension", check_pair, bad)
    bad = copy.deepcopy(data["window_cases"][-1])
    bad["singleton_origin_rows_hex"][5] = hex(int(bad["singleton_origin_rows_hex"][5], 16) ^ 1)
    reject_named("altered complete singleton origin", check_window, bad)
    bad = copy.deepcopy(data["window_cases"][-1])
    bad["last_required_block"] -= 1
    reject_named("shortened origin-clock endpoint", check_window, bad)
    bad = copy.deepcopy(data["window_cases"][-1])
    bad["e"] = bad["short_interval_e"]
    reject_named("short quiet interval substituted for the response window", check_window, bad)
    sources = [CAP_PATH] + [HERE / name for name in (
        "origin_events.py", "verify_origin_events.py", "verify_coverage.py",
        "left_completion.py", "finite_bridge.py", "RESULTS.md", "PREREGISTRATION.md")]
    receipt = {"verified": True, "method": "Independent original truth table, exact inverse cones and full finite-row replay",
               "spatial_identity": spatial, "legal_cases": legal, "same_difference_pair": pair,
               "window_controls": windows, "negative_controls_rejected": len(negatives),
               "negative_controls": negatives, "all_onset_exclusion_proved": False,
               "representatives_closed": [],
               "scope": "Necessary event deadlines and exact depth-21 faults; all-onset response-window coverage remains open",
               "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources},
               "artifact_sha256": {"origin_events.json": hashlib.sha256((HERE / "origin_events.json").read_bytes()).hexdigest()}}
    (HERE / "origin_events_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("verified", "spatial_identity", "same_difference_pair", "negative_controls_rejected", "all_onset_exclusion_proved")}))


if __name__ == "__main__":
    main()
