from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import full_step, reject
from verify_left_rank import sig

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def origin_checks(data):
    history = [int(z, 16) for z in data["complete_singleton_H_hex"]]
    assert history and history[0] == 1
    assert all(full_step(z, t) == history[t + 1] for t, z in enumerate(history[:-1]))
    maximum = 0
    for c in data["words"]:
        z = sig(tuple(reversed(c["dual"])))
        h = z.bit_length()
        maximum = max(maximum, h)
        assert c["only_possible_singleton_clock"] == h and int(c["signature_hex"], 16) == z
        assert h % 4 == c["residue"]
        row = history[h]
        actual = sum(((row >> i) & 1) << (h - 1 - i) for i in range(h))
        assert actual.bit_length() == h and int(c["actual_left_hex"], 16) == actual
        assert c["matches_actual_singleton_left"] == (actual == z)
    assert len(history) == maximum + 1
    for c in data["controls"]:
        word = data["words"][c["word_index"]]
        h = word["only_possible_singleton_clock"]
        right = history[h] >> (h + 1)
        center = history[h] >> h & 1
        assert c["actual_center"] == center and int(c["actual_right_hex"], 16) == right
        assert int(c["initial_right_hex"], 16) == c["s"] + 128 * c["r"]
        assert c["matches_actual_singleton_right"] == (right == int(c["initial_right_hex"], 16))
        assert c["actual_singleton_state"] == (word["matches_actual_singleton_left"] and c["matches_actual_singleton_right"] and center == 0)
    assert data["every_selected_word_excluded_from_actual_singleton_left"] == all(not c["matches_actual_singleton_left"] for c in data["words"])
    assert data["every_selected_control_excluded_from_actual_singleton_state"] == all(not c["actual_singleton_state"] for c in data["controls"])


def coverage(data):
    front = json.loads((HERE / "front_word_rank.json").read_text())
    graph = json.loads((HERE / "front_graph_result_1.json").read_text())
    expected_words, expected_controls = [], []
    for component in front["results"]:
        for trial in component["trials"]:
            c = trial["counterexample"]
            expected_words.append((trial["artifact"], c["word"]))
            expected_controls.append((len(expected_words) - 1, c["s"], c["r"]))
    positions = {}
    for i in sorted({c["label"][1] for c in graph["witness"] if c["label"][0] == "transition"}):
        expected_words.append(("front_graph_result_1.json", graph["basis"][i]["word"]))
        positions[tuple(expected_words[-1][1])] = len(expected_words) - 1
    for c in graph["complete_coupled_controls"]:
        expected_controls.append((positions[tuple(c["word"])], c["s"], c["r"]))
    assert [(c["artifact"], c["dual"]) for c in data["words"]] == expected_words
    assert [(c["word_index"], c["s"], c["r"]) for c in data["controls"]] == expected_controls


def scope(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["infinite_compatibility_claimed"] is False


def main():
    data = json.loads((HERE / "front_counter_origins.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    origin_checks(data)
    coverage(data)
    scope(data)
    depths = json.loads((HERE / "front_origin_defect_depths.json").read_text())
    expected = []
    for i, c in enumerate(data["words"]):
        h = c["only_possible_singleton_clock"]
        difference_bits = [(int(c["signature_hex"], 16) >> (h - 1 - j) & 1) !=
                           (int(c["actual_left_hex"], 16) >> (h - 1 - j) & 1) for j in range(h)]
        index = difference_bits.index(True)
        expected.append({"word_index": i, "clock": h, "first_outer_defect_index": index, "outer_width_detecting_defect": index + 1})
    assert depths["controls"] == expected
    assert depths["minimum_detecting_width"] == min(c["outer_width_detecting_defect"] for c in expected)
    assert depths["maximum_detecting_width"] == max(c["outer_width_detecting_defect"] for c in expected)
    assert depths["all_onset_exclusion_proved"] is False and depths["representatives_closed"] == []
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    bad = copy.deepcopy(data)
    bad["complete_singleton_H_hex"][1] = "0x0"
    bad_case("complete original singleton history altered", bad, origin_checks)
    bad = copy.deepcopy(data)
    bad["words"][0]["only_possible_singleton_clock"] += 4
    bad_case("finite word moved to another purported singleton clock", bad, origin_checks)
    bad = copy.deepcopy(data)
    bad["words"][0]["actual_left_hex"] = bad["words"][0]["signature_hex"]
    bad_case("actual full left origin replaced by counterword", bad, origin_checks)
    bad = copy.deepcopy(data)
    bad["controls"][0]["actual_right_hex"] = "0x0"
    bad_case("complete actual singleton right row discarded", bad, origin_checks)
    bad = copy.deepcopy(data)
    bad["controls"][0]["actual_singleton_state"] = True
    bad_case("front-admitted ghost control relabelled actual singleton", bad, origin_checks)
    bad = copy.deepcopy(data)
    bad["words"].pop()
    bad_case("decisive Farkas transition word omitted", bad, coverage)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("finite origin comparisons promoted to all-onset progress", bad, scope)
    sources = (Path(__file__), HERE / "verify_coverage.py", HERE / "verify_left_rank.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "all_selected_controls_have_unique_singleton_clocks_proved": True,
               "every_selected_word_excluded_from_actual_singleton_left": data["every_selected_word_excluded_from_actual_singleton_left"],
               "every_selected_control_excluded_from_actual_singleton_state": data["every_selected_control_excluded_from_actual_singleton_state"],
               "decisive_words": len(data["words"]), "decisive_controls": len(data["controls"]),
               "maximum_unique_clock": len(data["complete_singleton_H_hex"]) - 1,
               "minimum_front_width_detecting_selected_defects": depths["minimum_detecting_width"],
               "maximum_front_width_detecting_selected_defects": depths["maximum_detecting_width"],
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in
                                   ("front_counter_origins.json", "front_origin_defect_depths.json", "front_word_rank.json", "front_graph_result_1.json")}}
    (HERE / "front_counter_origins_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "decisive_words", "decisive_controls", "maximum_unique_clock", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
