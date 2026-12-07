from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import (DRIVE, cells, finite_step, full_step, integer,
                             inverse_cell, inverse_columns, local, reject)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def verify_right(rows, seed):
    assert rows[0] == seed
    xs = cells(seed, max(1, seed.bit_length()))
    for t, row in enumerate(rows):
        assert integer(xs) == row
        if t < len(rows) - 1:
            xs = finite_step(xs, DRIVE[t % 4])


def generic_inverse(rows):
    N = len(rows) - 1
    center = [DRIVE[t % 4] for t in range(N + 1)]
    columns = [center, [inverse_cell(center[t+1], center[t], rows[t] & 1) for t in range(N)]]
    for j in range(2, N + 1):
        current, right = columns[-1], columns[-2]
        columns.append([inverse_cell(current[t+1], current[t], right[t])
                        for t in range(len(current) - 1)])
    return columns


def verify_full(rows, width, initial_length):
    xs = cells(rows[0], initial_length)
    center = []
    for t, saved in enumerate(rows):
        assert integer(xs) == saved
        center.append(xs[width + t])
        if t < len(rows) - 1:
            padded = [0, 0] + xs + [0, 0]
            xs = [local(*padded[i:i+3]) for i in range(len(xs) + 2)]
    return center


def check_pulse(cases):
    assert [c["seed"] for c in cases] == [seed for seed in range(512) if seed & 3]
    births = 0
    for case in cases:
        rows = [int(value, 16) for value in case["rows_hex"]]
        assert len(rows) == 9
        verify_right(rows, case["seed"])
        heads = [rows[t] & 1 for t in (0, 4, 8)]
        assert case["heads"] == heads and heads != [0, 1, 0]
        assert case["next_prefix3"] == rows[4] & 7
        if heads[:2] == [0, 1]:
            assert cells(rows[4], 3) == [1, 1, 1] and heads[2] == 1
            births += 1
    assert births == 48
    return {"complete_nine_cell_A0_cones": len(cases), "birth_cones": births,
            "forbidden_head_word": "010"}


def check_defects(case):
    assert case["infinite_center_compatibility"] is False
    width, N = -case["initial_low_position"], case["horizon"]
    initial = int(case["initial_hex"], 16)
    right = [int(value, 16) for value in case["right_rows_hex"]]
    assert len(right) == N + 1 and int(case["right_seed"]) == initial >> (width + 1)
    verify_right(right, int(case["right_seed"]))
    columns = generic_inverse(right)
    assert [integer(column) for column in columns] == [int(value, 16) for value in case["inverse_columns_hex"]]
    saved = [int(value, 16) for value in case["actual_full_rows_hex"]]
    assert saved[0] == initial and len(saved) == N + 1
    center = verify_full(saved, width, case["initial_length"])
    expected_errors = [bit ^ DRIVE[t % 4] for t, bit in enumerate(center)]
    expected_defects = [center[0] ^ DRIVE[0]]
    for j in range(1, N + 1):
        old = (initial >> (width - j) & 1) if j <= width else 0
        expected_defects.append(columns[j][0] ^ old)
    assert case["origin_defects"] == expected_defects and case["actual_center_errors"] == expected_errors
    first = next((j for j, bit in enumerate(expected_errors) if bit), None)
    assert first == next((j for j, bit in enumerate(expected_defects) if bit), None)
    assert case["first_origin_defect"] == case["first_center_mismatch"] == first
    for j in range(N + 1):
        assert (not any(expected_defects[:j+1])) == (not any(expected_errors[:j+1]))
    disagreement = [j for j, (a, b) in enumerate(zip(expected_defects, expected_errors)) if a != b]
    assert case["later_vector_disagreements"] == disagreement
    if case["singleton_origin"]:
        T = case["onset"]
        assert T == width
        history = [int(value, 16) for value in case["complete_singleton_history_hex"]]
        assert len(history) == T + N + 1 and history[0] == 1 and history[T:] == saved
        for t in range(len(history) - 1):
            assert history[t+1] == full_step(history[t], t)
    else:
        record = case["source_record"]
        assert record["W"] == 86 and record["T"] == 100
        assert record["rule"] == 30 and record["word"] == "0011" and record["phase"] == 0
        assert len(record["witness"]) == 173 and integer(list(map(int, record["witness"]))) == initial
        assert initial.bit_count() > 1 and int(case["right_seed"]) & 3
        assert first == 101
        rectangle = case["zero_rectangle"]
        assert rectangle == {"first_depth": 90, "last_depth": 96, "first_time": 0, "last_time": 3}
        for j in range(90, 97):
            assert columns[j][:4] == [0]*4
            for t in range(4):
                actual = (saved[t] >> (86 + t - j) & 1) if j <= 86 + t else 0
                assert actual == 0
        assert case["zero_initial_interval"] == {"first_depth": 87, "last_depth": 99}
        assert all((initial >> (width - j) & 1) == 0 if j <= width else True for j in range(87, 100))
    return {"singleton_origin": case["singleton_origin"], "first_defect": first,
            "later_vector_disagreements": disagreement, "right_rows_replayed": len(right)}


def check_event(case):
    assert case["singleton_origin"] is False and case["infinite_center_compatibility"] is False
    rows = [int(value, 16) for value in case["right_rows_hex"]]
    assert len(rows) == 45 and case["seed"] & 3
    verify_right(rows, case["seed"])
    e = [row & 1 for row in rows[::4]]
    assert case["e"] == e
    if case["birth_gap"] is None:
        assert e[:5] == [0, 1, 1, 1, 0]
    else:
        k = case["birth_gap"]
        assert k in (4, 6, 7) and e[:2] == e[k:k+2] == [0, 1]
    full = case["full_completion"]
    assert full["initial_low_position"] == -40 and full["center_matches_through"] == 40
    assert full["initial_length"] == 41 + case["seed"].bit_length()
    history = [int(value, 16) for value in full["rows_hex"]]
    assert len(history) == 41 and history[0] >> 41 == case["seed"] and history[0].bit_count() > 1
    center = verify_full(history, 40, full["initial_length"])
    assert center == [DRIVE[t % 4] for t in range(41)]
    assert all(history[t] >> (41 + t) == rows[t] for t in range(41))
    return {"seed": case["seed"], "birth_gap": case["birth_gap"], "head_prefix": "".join(map(str, e))}


def check_rectangles():
    tested = 0
    for width in (2, 3, 4):
        for m in (1, 2, 3):
            length = width + 2*m
            for value in range(1 << length):
                xs, empty = cells(value, length), True
                for t in range(m + 1):
                    empty &= xs[m+t:m+t+width] == [0]*width
                    padded = [0, 0] + xs + [0, 0]
                    xs = [local(*padded[i:i+3]) for i in range(len(xs) + 2)]
                assert empty == (value == 0)
                tested += 1
    assert local(1, 0, 1) == 0
    return {"finite_rectangle_cones": tested, "width_one_extension_rejected": True}


def check_free_words(data):
    assert data["bounded_rectangle_searches"]["used_as_all_onset_coverage"] is False
    for case in data["free_rectangle_words"]:
        e = cells(case["word"], case["head_count"])
        columns = inverse_columns(e, case["last_depth"])
        assert all(columns[j][:4] == [0]*4 for j in range(case["first_depth"], case["last_depth"] + 1))
        if case["word"] == 102:
            assert all(e[i:i+3] != [0, 1, 0] for i in range(len(e) - 2))
        else:
            assert case["word"] == 202 and any(e[i:i+3] == [0, 1, 0] for i in range(len(e) - 2))


def main():
    data = json.loads((HERE / "origin_defects.json").read_text())
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    for name, expected in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    pulse = check_pulse(data["pulse_cases"])
    origins = [check_defects(case) for case in data["singleton_cases"]]
    rectangle = check_defects(data["legal_zero_rectangle"])
    assert any(case["later_vector_disagreements"] for case in data["singleton_cases"])
    events = [check_event(case) for case in data["legal_event_counterexamples"]]
    cones = check_rectangles()
    check_free_words(data)
    assert data["exploratory_observations"]["used_as_mathematical_proof"] is False
    negatives = []

    def reject_named(name, checker, malformed):
        reject(checker, malformed)
        negatives.append(name)

    bad = copy.deepcopy(data["pulse_cases"])
    bad[0]["heads"][2] ^= 1
    reject_named("altered legal pulse output", check_pulse, bad)
    bad = copy.deepcopy(data["singleton_cases"][1])
    bad["right_rows_hex"][4] = hex(int(bad["right_rows_hex"][4], 16) ^ 1)
    reject_named("illegal evolving right tail", check_defects, bad)
    bad = copy.deepcopy(data["singleton_cases"][1])
    bad["complete_singleton_history_hex"][2] = "0x0"
    reject_named("altered complete singleton history", check_defects, bad)
    bad = copy.deepcopy(data["singleton_cases"][1])
    bad["first_origin_defect"] += 1
    reject_named("delayed first origin defect", check_defects, bad)
    bad = copy.deepcopy(data["singleton_cases"][1])
    bad["origin_defects"] = bad["actual_center_errors"]
    reject_named("complete error vectors falsely identified", check_defects, bad)
    bad = copy.deepcopy(data["legal_zero_rectangle"])
    bad["zero_rectangle"]["last_depth"] = 97
    reject_named("unverified rectangle substituted", check_defects, bad)
    bad = copy.deepcopy(data["legal_zero_rectangle"])
    bad["singleton_origin"] = True
    bad["onset"] = 86
    bad["complete_singleton_history_hex"] = ["0x1"]*191
    reject_named("finite sustain witness promoted to singleton", check_defects, bad)
    bad = copy.deepcopy(data["legal_event_counterexamples"][0])
    bad["e"][4] = 1
    reject_named("transient three-one run promoted to latch", check_event, bad)
    bad = copy.deepcopy(data["legal_event_counterexamples"][1])
    bad["birth_gap"] = 7
    reject_named("four-block birth spacing replaced by seven", check_event, bad)
    bad = copy.deepcopy(data["legal_event_counterexamples"][0])
    bad["infinite_center_compatibility"] = True
    reject_named("finite legal control promoted to infinite compatibility", check_event, bad)
    sources = [HERE / name for name in ("origin_defects.py", "verify_origin_defects.py", "verify_coverage.py",
                                       "finite_bridge.py", "PREREGISTRATION.md", "RESULTS.md")]
    sources += [ROOT / "experiments/rule30/finite-row-sustain/generated/sustain_state.json",
                ROOT / "experiments/rule30/finite-row-sustain/sustain_sat.py"]
    receipt = {"verified": True, "method": "Independent original truth table, unique inverse cells and full finite-row replay",
               "pulse_constraint": pulse, "origin_defect_controls": origins,
               "legal_zero_rectangle": rectangle, "legal_event_counterexamples": events,
               "zero_rectangle_validation": cones, "negative_controls_rejected": len(negatives),
               "negative_controls": negatives, "exploratory_unsat_used_as_proof": False,
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "scope": "Exact legal pulse restriction and finite counterexamples; no universal rank/coverage",
               "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources},
               "artifact_sha256": {"origin_defects.json": hashlib.sha256((HERE / "origin_defects.json").read_bytes()).hexdigest()}}
    (HERE / "origin_defects_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: receipt[key] for key in ("verified", "pulse_constraint", "origin_defect_controls",
        "legal_zero_rectangle", "legal_event_counterexamples", "zero_rectangle_validation", "negative_controls_rejected",
        "all_onset_exclusion_proved")}))


if __name__ == "__main__":
    main()
