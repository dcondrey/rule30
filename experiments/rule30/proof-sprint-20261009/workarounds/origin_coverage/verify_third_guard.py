from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import DRIVE, cells, finite_step, full_step, integer, reject, shrink
from verify_left_rank import dual, left_step, sig

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def replay(data):
    source = json.loads((HERE / "front_counter_origins.json").read_text())
    assert len(data["five_cell_head_cones"]) == 32
    mu = []
    for z, c in enumerate(data["five_cell_head_cones"]):
        row = cells(z, 5)
        for boundary in DRIVE:
            row = shrink(row, boundary)
        assert len(row) == 1 and c["input"] == z and c["head"] == row[0]
        mu.append(row[0])
        row = cells(z, max(1, z.bit_length()))
        history = [integer(row)]
        for boundary in DRIVE:
            row = finite_step(row, boundary)
            history.append(integer(row))
        assert c["complete_right_rows_hex"] == [hex(v) for v in history]
    controls = data["selected_controls"]
    assert len(controls) == len(source["controls"]) == 202
    for i, (c, expected) in enumerate(zip(controls, source["controls"])):
        word = source["words"][expected["word_index"]]["dual"]
        assert c["source_control_index"] == i and c["word_index"] == expected["word_index"]
        assert c["word"] == word and (c["s"], c["r"]) == (expected["s"], expected["r"])
        macros, current = [], tuple(word)
        for _ in range(3):
            answer = dual(current)
            if answer is None:
                macros.append(None)
                break
            d, current = answer
            macros.append({"branch": d, "following": list(current)})
        assert c["macros"] == macros
        left = [sig(tuple(reversed(word)))]
        right = [integer(cells(int(expected["initial_right_hex"], 16), 11))]
        row = cells(right[0], max(1, right[0].bit_length()))
        for t in range(12):
            left.append(left_step(left[-1], DRIVE[t % 4]))
            row = finite_step(row, DRIVE[t % 4])
            right.append(integer(row))
        assert c["left_rows_hex"] == [hex(v) for v in left]
        assert c["right_rows_hex"] == [hex(v) for v in right]
        p = right[4] & 127
        assert c["next_seven_control"] == p
        forced = mu[p & 31]
        assert c["forced_third_head"] == forced == (right[8] & 1)
        assert [m["branch"] for m in macros[:2]] == [right[t] & 1 for t in (0, 4)]
        exists = len(macros) == 3 and macros[2] is not None
        assert exists == (left[8] & 15 in (0, 15))
        accepted = exists and macros[2]["branch"] == forced
        width = left[0].bit_length()
        initial = sum((left[0] >> j & 1) << (width - 1 - j) for j in range(width))
        initial |= right[0] << (width + 1)
        full = [initial]
        for t in range(12):
            full.append(full_step(full[-1], width + t))
        assert c["initial_low_position"] == -width and c["full_rows_hex"] == [hex(v) for v in full]
        trace = [v >> (width + t) & 1 for t, v in enumerate(full)]
        agrees = all(b == DRIVE[t % 4] for t, b in enumerate(trace))
        assert agrees == accepted
        assert c["center_trace"] == trace and c["center_matches_through_12"] == agrees
        assert c["third_macro_exists"] == exists and c["third_guard_accepted"] == accepted
        assert c["first_center_mismatch"] == next((t for t, b in enumerate(trace) if b != DRIVE[t % 4]), None)
    assert data["signed_countercontrols"] == 4 and data["farkas_transition_controls"] == 198
    assert data["signed_countercontrols_surviving"] == sum(c["third_guard_accepted"] for c in controls[:4])
    assert data["farkas_transition_controls_surviving"] == sum(c["third_guard_accepted"] for c in controls[4:])


def scope(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["all_word_descent_proved"] is False and data["infinite_compatibility_claimed"] is False


def main():
    data = json.loads((HERE / "third_guard.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    for name, digest in data["artifact_sha256"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
    replay(data)
    scope(data)
    negatives = []

    def bad_case(name, mutate, check=replay):
        bad = copy.deepcopy(data)
        mutate(bad)
        reject(check, bad)
        negatives.append(name)

    bad_case("five-cell causal cone altered", lambda d: d["five_cell_head_cones"][0].__setitem__("head", 1 - d["five_cell_head_cones"][0]["head"]))
    bad_case("lawfully forced third head replaced", lambda d: d["selected_controls"][0].__setitem__("forced_third_head", 1 - d["selected_controls"][0]["forced_third_head"]))
    bad_case("failed third guard relabelled accepted", lambda d: d["selected_controls"][0].__setitem__("third_guard_accepted", True))
    bad_case("complete right evolution changed", lambda d: d["selected_controls"][0]["right_rows_hex"].__setitem__(8, "0x0"))
    bad_case("complete full state changed", lambda d: d["selected_controls"][0]["full_rows_hex"].__setitem__(12, "0x0"))
    bad_case("accepted left macro discarded", lambda d: d["selected_controls"][0]["macros"].__setitem__(0, None))
    bad_case("selected Farkas transition omitted", lambda d: d["selected_controls"].pop())
    bad_case("finite guard test promoted to all-word descent", lambda d: d.__setitem__("all_word_descent_proved", True), scope)
    bad_case("finite guard test promoted to all-onset exclusion", lambda d: d.__setitem__("all_onset_exclusion_proved", True), scope)
    sources = (Path(__file__), HERE / "verify_coverage.py", HERE / "verify_left_rank.py", HERE / "THREE_GUARD_PREREGISTRATION.md")
    receipt = {"verified": True, "five_cell_cones_checked": 32, "complete_controls_replayed": 202,
               "signed_countercontrols_surviving": data["signed_countercontrols_surviving"],
               "farkas_transition_controls_surviving": data["farkas_transition_controls_surviving"],
               "all_onset_necessary_third_guard_condition_proved": True,
               "all_word_descent_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in ("third_guard.json", "front_counter_origins.json")}}
    (HERE / "third_guard_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "signed_countercontrols_surviving", "farkas_transition_controls_surviving", "negative_controls_rejected")}), flush=True)


if __name__ == "__main__":
    main()
