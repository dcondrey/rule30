from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

from verify_coverage import reject
from verify_front_counter_origins import origin_checks, scope

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def coverage(data):
    source = json.loads((HERE / "third_guard_rank.json").read_text())
    words, controls = [], []
    for component in source["results"]:
        for trial in component["trials"]:
            c = trial["counterexample"]
            words.append((trial["artifact"], component["residue"], c["word"]))
            controls.append((len(words) - 1, c["s"], c["r"]))
    assert [(c["artifact"], c["residue"], c["dual"]) for c in data["words"]] == words
    assert [(c["word_index"], c["s"], c["r"]) for c in data["controls"]] == controls


def main():
    data = json.loads((HERE / "third_guard_counter_origins.json").read_text())
    for name, value in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == value
    for name, value in data["artifact_sha256"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == value
    origin_checks(data)
    coverage(data)
    scope(data)
    negatives = []
    for name, mutate, check in (
        ("actual singleton history altered", lambda d: d["complete_singleton_H_hex"].__setitem__(1, "0x0"), origin_checks),
        ("unique actual clock changed", lambda d: d["words"][0].__setitem__("only_possible_singleton_clock", 77), origin_checks),
        ("ghost left word relabelled actual", lambda d: d["words"][0].__setitem__("matches_actual_singleton_left", True), origin_checks),
        ("full actual right row discarded", lambda d: d["controls"][0].__setitem__("actual_right_hex", "0x0"), origin_checks),
        ("third-guard counterword omitted", lambda d: d["words"].pop(), coverage),
        ("selected origin exclusions promoted to all-onset proof", lambda d: d.__setitem__("all_onset_exclusion_proved", True), scope),
    ):
        bad = copy.deepcopy(data)
        mutate(bad)
        reject(check, bad)
        negatives.append(name)
    sources = (Path(__file__), HERE / "verify_front_counter_origins.py", HERE / "verify_coverage.py", HERE / "verify_left_rank.py", HERE / "THREE_GUARD_ORIGINS_PREREGISTRATION.md")
    receipt = {"verified": True, "decisive_words": len(data["words"]), "maximum_unique_clock": len(data["complete_singleton_H_hex"]) - 1,
               "every_selected_word_excluded_from_actual_singleton_left": data["every_selected_word_excluded_from_actual_singleton_left"],
               "every_selected_control_excluded_from_actual_singleton_state": data["every_selected_control_excluded_from_actual_singleton_state"],
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in ("third_guard_counter_origins.json", "third_guard_rank.json")}}
    (HERE / "third_guard_counter_origins_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "decisive_words", "maximum_unique_clock", "every_selected_word_excluded_from_actual_singleton_left", "negative_controls_rejected")}), flush=True)


if __name__ == "__main__":
    main()
