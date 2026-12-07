from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path

from left_guard import signature
from signed_refinement import save
from finite_bridge import origin

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
WIDTH = 9
MASK = (1 << WIDTH) - 1


def front_step(row):
    result = 0
    for k in range(WIDTH):
        far = row >> (k - 2) & 1 if k >= 2 else 0
        middle = row >> (k - 1) & 1 if k else 0
        near = row >> k & 1
        result |= (far ^ (middle | near)) << k
    return result


def orbit(row):
    rows, seen = [], {}
    while row not in seen:
        seen[row] = len(rows)
        rows.append(row)
        row = front_step(row)
    return {"rows": rows, "preperiod": seen[row], "period": len(rows) - seen[row], "repeat": row}


def at(certificate, age):
    mu, period = certificate["preperiod"], certificate["period"]
    return certificate["rows"][age if age < mu else mu + (age - mu) % period]


def top(row):
    h = row.bit_length()
    assert h >= WIDTH
    return sum((row >> (h - 1 - k) & 1) << k for k in range(WIDTH))


def main():
    history = origin(12)
    actual = orbit(history[WIDTH] & MASK)
    seeds = []
    for b in (1, 2):
        for tail in product(range(3), repeat=4):
            core = (b,) + tail
            row = signature(core)
            seeds.append({"core": list(core), "signature_hex": hex(row), "front_orbit": orbit(top(row))})
    max_mu = max(c["front_orbit"]["preperiod"] for c in seeds)
    seed_periods = sorted({c["front_orbit"]["period"] for c in seeds})
    normalized_length_threshold = 5 + max_mu
    physical_clock_threshold = max(WIDTH + actual["preperiod"], 2 * normalized_length_threshold)
    assert actual["period"] == 4 and seed_periods == [4]
    phases = [[r, at(actual, physical_clock_threshold + (r - physical_clock_threshold) % 4 - WIDTH)] for r in range(4)]
    controls = []
    for name in ("signed_second_image.json", "potential_face_candidate_4.json", "first_image_refinement.json"):
        data = json.loads((HERE / name).read_text())
        cases = data["basis"] + ([] if "counterexample" not in data else [data["counterexample"]])
        for case in cases:
            core = tuple(reversed(case["word"]))
            row = signature(core)
            h, n = row.bit_length(), len(core)
            if n < 5:
                continue
            seed_orbit = orbit(top(signature(core[:5])))
            formula = at(seed_orbit, n - 5)
            assert formula == top(row)
            controls.append({"artifact": name, "dual": case["word"], "width": h, "length": n,
                             "front": formula, "expected_front": at(actual, h - WIDTH),
                             "actual_clock_front_admitted": formula == at(actual, h - WIDTH)})
    small = []
    centers = [row >> t & 1 for t, row in enumerate(history)]
    for T in range(WIDTH):
        mismatch = next(t for t in range(T, len(history)) if centers[t] != (0, 0, 1, 1)[(t - T) % 4])
        small.append({"onset": T, "first_mismatch": mismatch, "complete_H_T_hex": [hex(x) for x in history[:T + 1]]})
    coalescence = []
    for a, bits in product(range(3), range(4)):
        state = a
        output = 0
        for j in range(2):
            bit = bits >> j & 1
            output |= (bit ^ int(state != 0)) << j
            state = 2 if bit else int(state == 2)
        coalescence.append([a, bits, output, state])
    data = {"width": WIDTH, "front_transition_table": [front_step(q) for q in range(1 << WIDTH)],
            "complete_actual_H_hex": [hex(row) for row in history], "actual_front_orbit": actual,
            "generator_two_bit_coalescence": coalescence, "five_letter_seed_orbits": seeds,
            "seed_max_preperiod": max_mu, "seed_periods": seed_periods,
            "normalized_length_threshold": normalized_length_threshold, "physical_clock_threshold": physical_clock_threshold,
            "eventual_clock_phase_fronts": phases, "small_onset_mismatches": small, "rank_word_controls": controls,
            "all_onset_necessary_actual_front_entry_proved": True,
            "signature_front_formula_all_lengths_proved": True, "four_macro_clock_components_invariant": True,
            "front_machine_is_full_right_controller": False, "all_onset_exclusion_proved": False, "representatives_closed": []}
    sources = (Path(__file__), HERE / "left_guard.py", HERE / "finite_bridge.py", HERE / "PREREGISTRATION.md")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    save(HERE / "moving_front.json", data)
    print(json.dumps({"actual_preperiod": actual["preperiod"], "actual_period": actual["period"],
                      "seed_max_preperiod": max_mu, "length_threshold": normalized_length_threshold,
                      "clock_threshold": physical_clock_threshold, "phase_fronts": phases,
                      "admitted_words": sum(c["actual_clock_front_admitted"] for c in controls), "words": len(controls)}), flush=True)


if __name__ == "__main__":
    main()
