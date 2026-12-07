from __future__ import annotations

import hashlib
import json
from pathlib import Path

from finite_bridge import origin
from left_guard import original_left, signature
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    source = json.loads((HERE / "third_guard_rank.json").read_text())
    words, controls = [], []
    for component in source["results"]:
        for trial in component["trials"]:
            c = trial["counterexample"]
            words.append({"artifact": trial["artifact"], "residue": component["residue"], "dual": c["word"]})
            controls.append({"word_index": len(words) - 1, "s": c["s"], "r": c["r"],
                             "initial_right_hex": trial["complete_three_guard_control"]["right_rows_hex"][0]})
    values = [signature(tuple(reversed(c["dual"]))) for c in words]
    history = origin(max(v.bit_length() for v in values))
    for c, value in zip(words, values):
        h = value.bit_length()
        left = original_left(history[h], h)
        c.update(only_possible_singleton_clock=h, signature_hex=hex(value), actual_left_hex=hex(left),
                 matches_actual_singleton_left=value == left)
    for c in controls:
        h = words[c["word_index"]]["only_possible_singleton_clock"]
        right, center = history[h] >> (h + 1), history[h] >> h & 1
        c.update(actual_right_hex=hex(right), actual_center=center,
                 matches_actual_singleton_right=int(c["initial_right_hex"], 16) == right)
        c["actual_singleton_state"] = words[c["word_index"]]["matches_actual_singleton_left"] and c["matches_actual_singleton_right"] and center == 0
    sources = (Path(__file__), HERE / "finite_bridge.py", HERE / "left_guard.py", HERE / "THREE_GUARD_ORIGINS_PREREGISTRATION.md")
    save(HERE / "third_guard_counter_origins.json", {"words": words, "controls": controls,
         "complete_singleton_H_hex": [hex(v) for v in history],
         "every_selected_word_excluded_from_actual_singleton_left": all(not c["matches_actual_singleton_left"] for c in words),
         "every_selected_control_excluded_from_actual_singleton_state": all(not c["actual_singleton_state"] for c in controls),
         "all_onset_exclusion_proved": False, "representatives_closed": [], "infinite_compatibility_claimed": False,
         "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
         "artifact_sha256": {"third_guard_rank.json": hashlib.sha256((HERE / "third_guard_rank.json").read_bytes()).hexdigest()}})
    print(json.dumps({"words": len(words), "maximum_clock": len(history) - 1,
                      "actual_left_matches": sum(c["matches_actual_singleton_left"] for c in words),
                      "actual_right_matches": sum(c["matches_actual_singleton_right"] for c in controls)}), flush=True)


if __name__ == "__main__":
    main()
