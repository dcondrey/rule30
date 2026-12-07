from __future__ import annotations

import hashlib
import json
from pathlib import Path

from first_image_rank import path
from front_word_rank import recognizer
from offset_subsystem import word_geometry
from verify_coupled_image_rank import domain
from verify_first_image_rank import image_product
from verify_front_word_rank import product_graph, recognizer as verify_front
from verify_second_origin_image import FINAL, START, machine
from verify_third_guard_rank import head, three_graph

HERE = Path(__file__).resolve().parent


def main():
    candidate = json.loads((HERE / "extension_phase_input.json").read_text())
    offsets = {tuple(key): value for key, value in candidate["offsets"]}
    front = recognizer(1)
    verify_front(front)
    phase = {}
    for i, (suffix, counter) in enumerate(front["raw_states"]):
        if front["raw_accepting"][i]:
            part = front["partition"][i]
            if part in phase and phase[part] != counter - 9:
                raise ValueError("accepting clock state does not uniquely determine length mod four")
            phase[part] = counter - 9
    language = machine()
    results = []
    for case, pairs in candidate["bad_geometry_phase_cases"]:
        f, d, e, g, forbidden_phase = case
        print(json.dumps({"checking_complete_geometry": case}), flush=True)
        base = image_product(f, d, e, language=language, endpoints=(START, FINAL))
        base = product_graph(base, front, f)
        graph = three_graph(base, f, d, e, g)
        terminals = sorted(graph["terminals"])
        bad = [state for state in terminals if phase[state[5]] == forbidden_phase]
        digest = hashlib.sha256()
        for state in sorted(graph["edges"]):
            digest.update(json.dumps([state, sorted(graph["edges"][state])], separators=(",", ":")).encode())
            digest.update(b"\n")
        result = {"geometry_phase": case, "control_pairs": pairs,
                  "reachable_states_after_safe_base_pruning": len(graph["edges"]),
                  "live_states": len(graph["live"]),
                  "complete_graph_sha256": digest.hexdigest(),
                  "terminals": [[state, phase[state[5]]] for state in terminals],
                  "forbidden_phase_empty": not bad}
        if bad:
            word = (2, 0, 0, 2 * f) + path(graph, graph["start"], bad[0])
            if word_geometry(word, front, language) != (f, d, e, g) or len(word) % 4 != forbidden_phase:
                raise ValueError("complete-graph counterword fails independent language replay")
            result["counterword"] = word
        results.append(result)
        (HERE / "phase_extension_verification.json").write_text(json.dumps({"cases": results, "complete": False}, indent=2) + "\n")
        print(json.dumps(result), flush=True)
        del graph, base
    control_domain = domain(json.loads((HERE / "carry_width.json").read_text()))
    _, stable, pred, controls = control_domain
    covered = {tuple(c["geometry_phase"]): c["forbidden_phase_empty"] for c in results}
    obligations = []
    for s, p in sorted(controls):
        for f in sorted(pred[s]):
            for remainder in (1, 3):
                difference = offsets[p, (remainder + 2) % 4] - offsets[s, remainder]
                bound = -int(s & 1 == 0 and p & 1 == 1)
                excluded = covered.get((f, s & 1, p & 1, head(p), remainder), False)
                obligations.append({"case": [f, s, p], "length_mod4": remainder,
                                    "difference": difference, "bound": bound,
                                    "inequality_holds": difference <= bound,
                                    "language_proved_empty": excluded})
    passed = all(c["inequality_holds"] or c["language_proved_empty"] for c in obligations)
    sources = ("phase_extension_verify.py", "extension_phase_input.json", "moving_front.json",
               "verify_first_image_rank.py", "verify_front_word_rank.py", "verify_third_guard_rank.py",
               "verify_coupled_universal_rank.py", "verify_coupled_image_rank.py", "verify_second_origin_image.py")
    data = {"complete": True, "cases": results, "obligations": obligations,
            "offsets": candidate["offsets"], "uniform_lower_bound": min(offsets.values()),
            "clock_one_all_word_rank_proved": passed, "all_onset_exclusion_proved": False,
            "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources}}
    (HERE / "phase_extension_verification.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"complete": True, "obligations": len(obligations), "clock_one_all_word_rank_proved": passed}), flush=True)


if __name__ == "__main__":
    main()
