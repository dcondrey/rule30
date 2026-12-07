from __future__ import annotations

import hashlib
import json
from pathlib import Path

from finite_bridge import origin
from left_guard import signature, original_left
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    words, controls = [], []
    front = json.loads((HERE / "front_word_rank.json").read_text())
    for result in front["results"]:
        for trial in result["trials"]:
            c = trial["counterexample"]
            words.append({"artifact": trial["artifact"], "residue": result["residue"], "dual": c["word"]})
            controls.append({"word_index": len(words) - 1, "s": c["s"], "r": c["r"], "initial_right_hex": trial["complete_coupled_control"]["right_rows_hex"][0]})
    graph = json.loads((HERE / "front_graph_result_1.json").read_text())
    ids = sorted({c["label"][1] for c in graph["witness"] if c["label"][0] == "transition"})
    positions = {}
    for i in ids:
        words.append({"artifact": "front_graph_result_1.json", "basis_index": i, "residue": 1, "dual": graph["basis"][i]["word"]})
        positions[tuple(words[-1]["dual"])] = len(words) - 1
    for c in graph["complete_coupled_controls"]:
        controls.append({"word_index": positions[tuple(c["word"])], "s": c["s"], "r": c["r"], "initial_right_hex": c["right_rows_hex"][0]})
    values = [signature(tuple(reversed(c["dual"]))) for c in words]
    maximum = max(z.bit_length() for z in values)
    history = origin(maximum)
    for c, value in zip(words, values):
        h = value.bit_length()
        actual = original_left(history[h], h)
        c.update(only_possible_singleton_clock=h, signature_hex=hex(value), actual_left_hex=hex(actual),
                 matches_actual_singleton_left=value == actual)
    for c in controls:
        h = words[c["word_index"]]["only_possible_singleton_clock"]
        right = history[h] >> (h + 1)
        center = history[h] >> h & 1
        c.update(actual_right_hex=hex(right), actual_center=center,
                 matches_actual_singleton_right=int(c["initial_right_hex"], 16) == right)
        c["actual_singleton_state"] = words[c["word_index"]]["matches_actual_singleton_left"] and c["matches_actual_singleton_right"] and center == 0
    sources = (Path(__file__), HERE / "finite_bridge.py", HERE / "left_guard.py", HERE / "PREREGISTRATION.md")
    data = {"complete_singleton_H_hex": [hex(z) for z in history], "words": words, "controls": controls,
            "every_selected_word_excluded_from_actual_singleton_left": all(not c["matches_actual_singleton_left"] for c in words),
            "every_selected_control_excluded_from_actual_singleton_state": all(not c["actual_singleton_state"] for c in controls),
            "all_onset_exclusion_proved": False, "representatives_closed": [], "infinite_compatibility_claimed": False,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    depths = []
    for i, c in enumerate(words):
        difference = int(c["signature_hex"], 16) ^ int(c["actual_left_hex"], 16)
        assert difference
        index = c["only_possible_singleton_clock"] - difference.bit_length()
        depths.append({"word_index": i, "clock": c["only_possible_singleton_clock"],
                       "first_outer_defect_index": index, "outer_width_detecting_defect": index + 1})
    save(HERE / "front_origin_defect_depths.json", {"controls": depths,
         "minimum_detecting_width": min(c["outer_width_detecting_defect"] for c in depths),
         "maximum_detecting_width": max(c["outer_width_detecting_defect"] for c in depths),
         "all_onset_exclusion_proved": False, "representatives_closed": []})
    save(HERE / "front_counter_origins.json", data)
    print(json.dumps({"words": len(words), "controls": len(controls), "maximum_clock": maximum,
                      "actual_left_matches": sum(c["matches_actual_singleton_left"] for c in words),
                      "actual_right_matches": sum(c["matches_actual_singleton_right"] for c in controls)}), flush=True)


if __name__ == "__main__":
    main()
