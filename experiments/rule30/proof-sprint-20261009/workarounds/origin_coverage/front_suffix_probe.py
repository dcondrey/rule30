from __future__ import annotations

import hashlib
import json
from fractions import Fraction
from pathlib import Path

from coupled_birth_rank import cones, full_control, rank_value
from coupled_image_rank import image_domain, necessary_model
from free_left_reachability import search
from front_word_rank import recognizer
from left_guard import signature
from left_rank import dual, phi
from second_origin_image import machine, member
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def main():
    stable, pred, edges = image_domain(cones())
    model = necessary_model([], stable, pred, edges)
    language = machine()
    results = []
    for name in ("signed_second_image.json", "potential_face_candidate_4.json"):
        point = json.loads((HERE / name).read_text())
        named = {tuple(k): Fraction(v) for k, v in point["primal_values"] if k[0] in ("weight", "offset")}
        values = [named[key] for key in model.variables]
        old = point["counterexample"]
        s, p, r, f = [old[k] for k in ("s", "p", "r", "f")]
        original = tuple(old["word"])
        n = len(original)
        residue = (2 * n - 1) % 4
        patterns = dict(recognizer(residue)["patterns"])[n % 4]
        trials, counter = [], None
        for suffix in patterns:
            word = original[:-5] + tuple(suffix)
            first = dual(word)
            second = None if first is None else dual(first[1])
            accepted = first is not None and second is not None and (first[0], second[0]) == (s & 1, p & 1)
            accepted = accepted and phi(word) == 0 and member(language, tuple(reversed(word)))
            if not accepted:
                continue
            gain = rank_value(model, values, p, first[1]) - rank_value(model, values, s, word)
            trials.append({"word": list(word), "difference": str(gain)})
            if gain > -int(s & 1 == 0 and p & 1 == 1):
                counter = {"word": list(word), "following": list(first[1]), "branches": [first[0], second[0]],
                           "f": f, "s": s, "p": p, "r": r, "difference": str(gain), "bound": -int(s & 1 == 0 and p & 1 == 1)}
                break
        result = {"artifact": name, "residue": residue, "patterns_tested": len(patterns), "accepted_trials": trials,
                  "counterexample": counter, "complete_coupled_control": None if counter is None else full_control(counter, s, r)}
        if counter is not None:
            ancestry = search(signature(tuple(reversed(counter["word"]))))
            result["free_origin_ancestry"] = ancestry
        results.append(result)
        print(json.dumps({"artifact": name, "residue": residue, "accepted_trials": len(trials), "counter": counter,
                          "free_origin_reachable": None if counter is None else ancestry["free_origin_reachable"],
                          "ancestor_nodes": None if counter is None else len(ancestry["graph"])}), flush=True)
    sources = (Path(__file__), HERE / "front_word_rank.py", HERE / "free_left_reachability.py", HERE / "moving_front.py",
               HERE / "coupled_birth_rank.py", HERE / "coupled_image_rank.py", HERE / "left_rank.py", HERE / "PREREGISTRATION.md")
    save(HERE / "front_suffix_probe.json", {"results": results, "all_word_descent_proved": False,
         "all_onset_exclusion_proved": False, "representatives_closed": [],
         "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}})


if __name__ == "__main__":
    main()
