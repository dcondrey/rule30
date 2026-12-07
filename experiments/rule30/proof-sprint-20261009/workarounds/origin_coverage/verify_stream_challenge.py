from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import (CAP_PATH, DRIVE, cells, check_closed_prefix, finite_step,
                             full_step, integer, inverse_columns, local, reject)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def check_map(data):
    assert data["finite_autonomous_pair_machine"] is False
    table = data["spatial_block_table"]
    assert len(table) == 512
    for R in range(16):
        for C in range(16):
            for next_head in range(2):
                N = table[32*R + 2*C + next_head]
                assert type(N) is int and 0 <= N < 16
                for phase in range(4):
                    output = (C >> (phase + 1) & 1) if phase < 3 else next_head
                    assert local(N >> phase & 1, C >> phase & 1, R >> phase & 1) == output
    return 512


def check_legal(case):
    seed = case["seed"]
    assert seed in (7, 38, 59, 94) and case["inverse_depth"] == 128
    assert case["singleton_origin"] is False and case["infinite_center_compatibility"] is False
    rows = [int(value, 16) for value in case["right_rows_hex"]]
    assert len(rows) == 257 and rows[0] == seed
    xs = cells(seed, seed.bit_length())
    for t, saved in enumerate(rows):
        assert integer(xs) == saved
        if t < 256:
            xs = finite_step(xs, DRIVE[t % 4])
    e = [value & 1 for value in rows[::4]]
    assert case["e"] == e and all(value & 3 for value in rows[::4])
    columns = inverse_columns(e, 128)
    pairs = []
    largest = 0
    for k in range(64):
        run = 0
        for j in range(129):
            part = columns[j][4*k:4*k+4]
            run = run + 1 if len(part) == 4 and part == [0]*4 else 0
            largest = max(largest, run)
            if run >= 2:
                pairs.append((j, k))
    assert sorted(pairs)[0] == tuple(case["first_zero_pair"])
    assert len(pairs) == case["zero_pair_count"]
    best = case["largest_checked_zero_run"]
    assert best["length"] == largest == best["last_depth"] - best["first_depth"] + 1
    assert all(columns[j][4*best["block"]:4*best["block"]+4] == [0]*4
               for j in range(best["first_depth"], best["last_depth"] + 1))
    cap = case["capture"]
    check_closed_prefix(rows[4*cap["block"]], cap["closed_prefix"])
    full = case["full_completion"]
    assert full["initial_low_position"] == -128
    assert full["initial_length"] == 129 + seed.bit_length()
    assert full["center_matches_through"] == 128
    history = [int(value, 16) for value in full["rows_hex"]]
    assert len(history) == 129 and history[0] >> 129 == seed and history[0].bit_count() > 1
    xs = cells(history[0], full["initial_length"])
    j, k = case["first_zero_pair"]
    for t, saved in enumerate(history):
        assert integer(xs) == saved and xs[128 + t] == DRIVE[t % 4]
        assert saved >> (129 + t) == rows[t]
        if 4*k <= t < 4*k + 4:
            assert xs[128 + t - j] == xs[128 + t - j + 1] == 0
        if t < 128:
            padded = [0, 0] + xs + [0, 0]
            xs = [local(*padded[i:i+3]) for i in range(len(xs) + 2)]
    return {"seed": seed, "zero_pair": case["first_zero_pair"], "zero_pairs": len(pairs),
            "largest_checked_zero_run": largest, "full_rows_replayed": len(history)}


def response(e, T, t):
    relative = t - T
    return e[relative // 4] if relative % 4 == 0 else int(relative % 4 == 1)


def check_window(case):
    T, a, r, q = [case[name] for name in ("onset", "first_block", "phase_offset", "block_period")]
    assert case["response_kind"] == "Synthetic A0 inverse-cone control"
    assert case["singleton_origin"] is False and case["infinite_center_compatibility"] is False
    t0, Q = T + 4*a + r, 4*q
    assert case["response_onset"] == t0 and 0 <= r <= 3 and q > 0
    U, m = 2*t0 + 2*Q, t0 + Q
    assert (case["center_horizon"], case["inverse_depth"]) == (U, m)
    phase_zero_times = [t for t in range(t0, 2*t0 + Q) if (t - T) % 4 == 0]
    A, B = (phase_zero_times[0] - T) // 4, (phase_zero_times[-1] - T) // 4
    assert [case["first_compared_head"], case["last_compared_head"], case["last_required_head"]] == [A, B, B + q]
    assert A == a + int(r > 0) and B == 2*a + q + (T + 2*r - 1) // 4
    e = case["e"]
    for t in range(t0, 2*t0 + Q):
        assert response(e, T, t) == response(e, T, t + Q)
    columns = inverse_columns(e, m)
    compared = [columns[m][t0 - T], columns[m][t0 - T + Q]]
    assert compared == case["equal_inverse_edge_bits"] and compared[0] == compared[1]
    cropped = case["short_interval_e"]
    assert [i for i, (x, y) in enumerate(zip(e, cropped)) if x != y] == [B + q]
    failure = T + 4*B
    assert failure == case["short_interval_failure_time"] and t0 <= failure < 2*t0 + Q
    assert response(cropped, T, failure) != response(cropped, T, failure + Q)
    return {"T": T, "a": a, "r": r, "q": q}


def check_nonconstant(case, legal_by_seed):
    saved = legal_by_seed[case["seed"]]
    T, a, q = [case[name] for name in ("onset", "first_block", "block_period")]
    assert case["infinite_center_compatibility"] is False and q > 1
    assert case["q1_window_at_same_start"] is False
    t0, Q = T + 4*a, 4*q
    e = saved["e"]
    for t in range(t0, 2*t0 + Q):
        assert response(e, T, t) == response(e, T, t + Q)
    assert any(response(e, T, t) != response(e, T, t + 4) for t in range(t0, 2*t0 + 4))
    A, B = a, 2*a + q + (T - 1) // 4
    assert case["first_compared_head"] == A and case["last_compared_head"] == B
    assert case["last_required_head"] == B + q and case["head_word"] == e[A:B+q+1]
    assert case["response_onset"] == t0 and case["center_horizon"] == 2*t0 + 2*Q
    assert case["existing_capture_block"] == saved["capture"]["block"] > a
    if case["singleton_right_origin"]:
        history = [int(value, 16) for value in case["complete_singleton_origin_rows_hex"]]
        assert len(history) == T + 1 and history[0] == 1
        for t in range(T):
            assert history[t + 1] == full_step(history[t], t)
        assert history[-1] >> (T + 1) == case["seed"]
        row = history[-1]
        for t in range(T, case["center_horizon"] + 1):
            if row >> t & 1 != DRIVE[(t - T) % 4]:
                assert case["actual_first_center_mismatch"] == t
                break
            row = full_step(row, t)
        else:
            raise AssertionError("finite response wrongly promoted to center agreement")
    return {"seed": case["seed"], "T": T, "a": a, "Q": Q}


def check_free(case):
    assert case["onset"] == 6
    assert case["legal_finite_right_response_asserted"] is False
    assert case["singleton_origin"] is False and case["infinite_center_compatibility"] is False
    e = [int(bit) for bit in case["e_word"]]
    word = [0]
    for _ in range(9):
        word = [bit for x in word for bit in (x, 1 ^ x)]
    assert e == word and len(e) == 512
    assert all(e[2*n] == e[n] and e[2*n+1] == 1 ^ e[n] for n in range(256))
    for start in range(256):
        for q in range(1, 65):
            assert any(e[start+i] != e[start+i+q] for i in range(q+1))
    checks = case["window_mismatch_witnesses"]
    assert len(checks) == 33*4*64
    assert [row[:3] for row in checks] == [[a, r, q] for a in range(33) for r in range(4) for q in range(1, 65)]
    for a, r, q, k in checks:
        t0, Q = 6 + 4*a + r, 4*q
        comparison_times = [t for t in range(t0, 2*t0 + Q) if (t - 6) % 4 == 0]
        required_heads = [(t - 6) // 4 for t in comparison_times]
        assert k in required_heads and e[k] != e[k+q]
        assert len(required_heads) + q > 2*q
    assert all(any(e[k] != e[a] for k in range(a + 1, 2*a + 4)) for a in range(129))
    return {"bounded_overlap_checks": 256*64, "bounded_window_failures": len(checks),
            "legal_finite_response_claim": False}


def main():
    data = json.loads((HERE / "stream_challenge.json").read_text())
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    for name, expected in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    maps = check_map(data)
    legal = [check_legal(case) for case in data["legal_cases"]]
    by_seed = {case["seed"]: case for case in data["legal_cases"]}
    windows = [check_window(case) for case in data["window_controls"]]
    nonconstant = [check_nonconstant(case, by_seed) for case in data["nonconstant_legal_windows"]]
    free = check_free(data["free_stream_negative_control"])
    negatives = []

    def reject_named(name, checker, malformed):
        reject(checker, malformed)
        negatives.append(name)

    bad = copy.deepcopy(data)
    bad["spatial_block_table"][1] ^= 8
    reject_named("discarded next block head", check_map, bad)
    bad = copy.deepcopy(data)
    bad["finite_autonomous_pair_machine"] = True
    reject_named("stream transducer promoted to finite autonomous machine", check_map, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["right_rows_hex"][4] = hex(int(bad["right_rows_hex"][4], 16) ^ 1)
    reject_named("illegal finite tail evolution", check_legal, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["first_zero_pair"] = [2, 0]
    reject_named("false joint zero witness", check_legal, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["full_completion"]["rows_hex"][3] = hex(int(bad["full_completion"]["rows_hex"][3], 16) ^ (1 << 128))
    reject_named("altered finite full-row history", check_legal, bad)
    bad = copy.deepcopy(data["legal_cases"][-1])
    bad["singleton_origin"] = True
    reject_named("nonsingleton realization labelled singleton", check_legal, bad)
    bad = copy.deepcopy(data["window_controls"][-1])
    bad["last_required_head"] -= 1
    reject_named("shortened all-period endpoint", check_window, bad)
    bad = copy.deepcopy(data["window_controls"][-1])
    bad["e"] = bad["short_interval_e"]
    reject_named("periodic head word shortened by one sample", check_window, bad)
    bad = copy.deepcopy(data["nonconstant_legal_windows"][0])
    bad["q1_window_at_same_start"] = True
    reject_named("nonconstant window incorrectly reduced to period four", lambda c: check_nonconstant(c, by_seed), bad)
    bad = copy.deepcopy(data["nonconstant_legal_windows"][0])
    bad["complete_singleton_origin_rows_hex"][2] = "0x0"
    reject_named("altered singleton onset history", lambda c: check_nonconstant(c, by_seed), bad)
    bad = copy.deepcopy(data["free_stream_negative_control"])
    bad["e_word"] = "1" + bad["e_word"][1:]
    reject_named("altered morphism fixed point", check_free, bad)
    bad = copy.deepcopy(data["free_stream_negative_control"])
    bad["legal_finite_right_response_asserted"] = True
    reject_named("free stream promoted to legal finite response", check_free, bad)
    sources = [CAP_PATH] + [HERE / name for name in (
        "stream_challenge.py", "verify_stream_challenge.py", "verify_coverage.py",
        "left_completion.py", "finite_bridge.py", "RESULTS.md", "PREREGISTRATION.md")]
    receipt = {"verified": True, "method": "Independent numbered original truth table, inverse cones, cell-list histories and morphism iteration",
               "spatial_block_assignments": maps, "legal_cases": legal,
               "all_phase_window_controls": len(windows), "nonconstant_legal_windows": nonconstant,
               "free_stream_negative_control": free, "negative_controls_rejected": len(negatives),
               "negative_controls": negatives, "all_onset_exclusion_proved": False,
               "representatives_closed": [],
               "scope": "Exact transition/endpoints and negative controls; no full-state rank or all-onset coverage",
               "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources},
               "artifact_sha256": {"stream_challenge.json": hashlib.sha256((HERE / "stream_challenge.json").read_bytes()).hexdigest()}}
    (HERE / "stream_challenge_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in (
        "verified", "spatial_block_assignments", "legal_cases", "all_phase_window_controls",
        "nonconstant_legal_windows", "free_stream_negative_control", "negative_controls_rejected", "all_onset_exclusion_proved")}))


if __name__ == "__main__":
    main()
