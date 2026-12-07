from __future__ import annotations

import hashlib
import json
from pathlib import Path

from finite_bridge import block
from left_guard import left_step, signature
from left_rank import dual
from origin_defects import driven, full_history
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
DRIVE = (0, 0, 1, 1)


def evaluate(word, right):
    current = tuple(word)
    macros = []
    for _ in range(3):
        answer = dual(current)
        if answer is None:
            macros.append(None)
            break
        branch, following = answer
        macros.append({"branch": branch, "following": list(following)})
        current = following
    left = [signature(tuple(reversed(word)))]
    for t in range(12):
        left.append(left_step(left[-1], DRIVE[t % 4]))
    right_rows = driven(right, 12)
    width = left[0].bit_length()
    initial = sum((left[0] >> j & 1) << (width - 1 - j) for j in range(width))
    initial |= right << (width + 1)
    full = full_history(initial, 12)
    trace = [row >> (width + t) & 1 for t, row in enumerate(full)]
    forced = block(right_rows[4] & 31) & 1
    assert forced == right_rows[8] & 1
    assert len(macros) >= 2 and all(c is not None for c in macros[:2])
    assert [c["branch"] for c in macros[:2]] == [right_rows[t] & 1 for t in (0, 4)]
    exists = len(macros) == 3 and macros[2] is not None
    accepted = exists and macros[2]["branch"] == forced
    agrees = all(bit == DRIVE[t % 4] for t, bit in enumerate(trace))
    assert agrees == accepted
    return {"macros": macros, "next_seven_control": right_rows[4] & 127,
            "forced_third_head": forced, "third_macro_exists": exists,
            "third_guard_accepted": accepted,
            "left_rows_hex": [hex(row) for row in left],
            "right_rows_hex": [hex(row) for row in right_rows],
            "full_rows_hex": [hex(row) for row in full],
            "initial_low_position": -width, "center_trace": trace,
            "center_matches_through_12": agrees,
            "first_center_mismatch": next((t for t, b in enumerate(trace) if b != DRIVE[t % 4]), None)}


def main():
    source = json.loads((HERE / "front_counter_origins.json").read_text())
    cones = [{"input": z, "head": block(z) & 1, "complete_right_rows_hex":
              [hex(row) for row in driven(z, 4)]} for z in range(32)]
    controls = []
    for i, c in enumerate(source["controls"]):
        word = source["words"][c["word_index"]]["dual"]
        result = evaluate(word, int(c["initial_right_hex"], 16))
        controls.append({"source_control_index": i, "word_index": c["word_index"],
                         "word": word, "s": c["s"], "r": c["r"], **result})
    sources = (Path(__file__), HERE / "finite_bridge.py", HERE / "left_guard.py",
               HERE / "left_rank.py", HERE / "origin_defects.py", HERE / "THREE_GUARD_PREREGISTRATION.md")
    data = {"five_cell_head_cones": cones, "selected_controls": controls,
            "signed_countercontrols": 4,
            "signed_countercontrols_surviving": sum(c["third_guard_accepted"] for c in controls[:4]),
            "farkas_transition_controls": len(controls) - 4,
            "farkas_transition_controls_surviving": sum(c["third_guard_accepted"] for c in controls[4:]),
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "all_word_descent_proved": False, "infinite_compatibility_claimed": False,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
            "artifact_sha256": {"front_counter_origins.json": hashlib.sha256((HERE / "front_counter_origins.json").read_bytes()).hexdigest()}}
    save(HERE / "third_guard.json", data)
    print(json.dumps({k: data[k] for k in ("signed_countercontrols_surviving", "farkas_transition_controls", "farkas_transition_controls_surviving")}), flush=True)


if __name__ == "__main__":
    main()
