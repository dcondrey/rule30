from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

from front_word_rank import recognizer
from offset_subsystem import negative_cycle, word_geometry
from verify_coupled_image_rank import domain
from verify_front_word_rank import recognizer as verify_front
from verify_left_rank import INV, PREFIXES, dual, rank
from verify_second_origin_image import machine
from verify_third_guard_rank import head
from verify_two_carry_rank import automaton, cycle_checker
from verify_witness_structure import replay

HERE = Path(__file__).resolve().parent
ORIGIN_INITIAL, ORIGIN_FINAL, ORIGIN_ADVANCE = automaton()
ADDITIVE = ("length", "letter", "zero_carry_zero", "carry_coordinate")


def obstruction_screen(sums, coefficient_bounds, required_bound=-1):
    if len(sums) != len(coefficient_bounds):
        raise ValueError("coefficient domains do not match the obstruction sums")
    if any(lower is not None and upper is not None and lower > upper for lower, upper in coefficient_bounds):
        raise ValueError("empty coefficient interval")
    minimum = Fraction(0)
    for total, (lower, upper) in zip(sums, coefficient_bounds):
        if not total:
            continue
        endpoint = lower if total > 0 else upper
        if endpoint is None:
            return {"can_break_this_sum": True, "minimum": "-infinity"}
        minimum += total * endpoint
    return {"can_break_this_sum": minimum <= required_bound, "minimum": str(minimum)}


@lru_cache(maxsize=None)
def carry_counts(control, word):
    q, counts = 15 * (control & 1), Counter()
    for a in word:
        counts[q, a] += 1
        q, _ = INV[a, q]
    if q:
        raise ValueError("feature input fails its branch guard")
    return counts


def letter_weight(spec, control, q, a):
    if spec.get("control") is not None and control != spec["control"]:
        return 0
    if "controls" in spec and control not in spec["controls"]:
        return 0
    if spec["kind"] == "length":
        return 1
    if spec["kind"] == "letter":
        return int(a == spec["letter"])
    if spec["kind"] == "zero_carry_zero":
        return int(q == 0 and a == 0)
    if spec["kind"] == "carry_coordinate":
        return int(q == spec["carry"] and a == spec["letter"])
    raise ValueError("feature is not carry-additive")


def feature(spec, control, word):
    word = tuple(word)
    if spec.get("control") is not None and control != spec["control"]:
        return 0
    if "controls" in spec and control not in spec["controls"]:
        return 0
    kind = spec["kind"]
    if kind in ADDITIVE:
        return sum(count * letter_weight(spec, control, q, a)
                   for (q, a), count in carry_counts(control, word).items())
    if kind == "phase_one":
        return int(len(word) % 4 == 1)
    if kind == "suffix_12121":
        return int(word[-5:] == (1, 2, 1, 2, 1))
    if kind == "origin_3ff8":
        mask = ORIGIN_INITIAL
        for a in word:
            mask = ORIGIN_ADVANCE(mask, a)
        return int(mask == 0x3FF8)
    if kind == "phi":
        return rank(word)[0]
    raise ValueError("unknown feature")


def delta(spec, checked):
    _, s, p, _ = checked["case"]
    result = feature(spec, p, checked["chain"][1]) - feature(spec, s, checked["word"])
    if spec["kind"] in ADDITIVE:
        q, boundary = 15 * (p & 1), 0
        for a in PREFIXES[s & 1]:
            boundary += letter_weight(spec, p, q, a)
            q, _ = INV[a, q]
        scanned = sum(letter_weight(spec, p, row["source"][1], row["b"])
                      - letter_weight(spec, s, row["source"][0], row["a"])
                      for row in checked["path"])
        terminal = -2 * letter_weight(spec, p, 0, 0)
        if result != boundary + scanned + terminal:
            raise ValueError("complete feature difference disagrees with its boundary identity")
    return result


def eleven_row_repair(spec, checks, stable):
    deltas = [delta(spec, c) for c in checks]
    total = sum(deltas)
    if total >= 0:
        return None
    coefficient = Fraction(-1, total)
    offsets = {s: Fraction(0) for s in stable}
    first = checks[0]["case"][1]
    current = Fraction(0)
    for checked, increment in zip(checks, deltas):
        _, s, p, _ = checked["case"]
        if offsets[s] != current:
            raise ValueError("obstruction is not a simple directed control circuit")
        current += checked["bound"] - coefficient * increment
        offsets[p] = current
    if offsets[first] != 0 or any(offsets[c["case"][2]] - offsets[c["case"][1]]
                                  + coefficient * increment != c["bound"]
                                  for c, increment in zip(checks, deltas)):
        raise ValueError("analytic repair does not satisfy all eleven inequalities")
    return coefficient, offsets


def main():
    archived = json.loads((HERE / "witness_structure_obstruction.json").read_text())
    if not archived["verified"] or archived["symbolic_sum_bound"] != -1 or archived["symbolic_sum_coefficients"]:
        raise ValueError("missing exact archived obstruction")
    for name, digest in archived["source_sha256"].items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"archived obstruction source changed: {name}")
    checks = archived["checks"]
    point = json.loads((HERE / "sparse_quotient.json").read_text())
    support = {tuple(key) for key in point["support"]}
    active = {key[1] for key in support}
    controls_on_circuit = {c["case"][1] for c in checks}
    if active & controls_on_circuit:
        raise ValueError("old support is not identically absent on the obstruction")
    control_domain = domain(json.loads((HERE / "carry_width.json").read_text()))
    cones, stable, pred, controls = control_domain
    front, origin = recognizer(1), machine()
    verify_front(front)
    frozen = json.loads((HERE / "sparse_quotient_input.json").read_text())
    words = {tuple(c["word"]) for c in frozen["basis"]}
    words.update(tuple(c["word"]) for c in checks)
    phase_check = json.loads((HERE / "phase_extension_verification.json").read_text())
    if not phase_check["complete"]:
        raise ValueError("complete phase-extension automaton check is unfinished")
    words.update(tuple(c["counterword"]) for c in phase_check["cases"] if "counterword" in c)
    geometric_words = []
    for word in sorted(words, key=lambda word: (len(word), word)):
        case = word_geometry(word, front, origin)
        if case is None:
            raise ValueError("a retained test word is outside the exact required language")
        geometric_words.append((case, word, dual(word)[1]))
    obligations = []
    for (f, d, e, g), word, following in geometric_words:
        for s, p in sorted(controls):
            if f in pred[s] and (s & 1, p & 1, head(p)) == (d, e, g):
                obligations.append((f, s, p, word, following, -int(d == 0 and e == 1)))
    check_cycle = cycle_checker(front)
    for cycle in frozen["live_cycles"]:
        check_cycle(cycle)
    specs = [
        {"name": "global_length", "kind": "length"},
        *({"name": f"global_count_{a}", "kind": "letter", "letter": a} for a in range(3)),
        {"name": "global_phi", "kind": "phi"},
        {"name": "global_zero_carry_zero", "kind": "zero_carry_zero"},
        {"name": "length_at_55", "kind": "length", "control": 55},
        {"name": "length_at_114", "kind": "length", "control": 114},
        {"name": "count_0_at_55", "kind": "letter", "letter": 0, "control": 55},
        {"name": "zero_carry_zero_at_55", "kind": "zero_carry_zero", "control": 55},
        {"name": "count_2_at_42", "kind": "letter", "letter": 2, "control": 42},
        {"name": "phase_one_at_42", "kind": "phase_one", "control": 42},
        {"name": "origin_3ff8_at_42", "kind": "origin_3ff8", "control": 42},
        {"name": "suffix_12121_at_42", "kind": "suffix_12121", "control": 42},
        {"name": "carry_13_zero_at_39", "kind": "carry_coordinate", "control": 39, "carry": 13, "letter": 0},
        {"name": "carry_13_zero_at_39_or_103", "kind": "carry_coordinate", "controls": [39, 103], "carry": 13, "letter": 0},
    ]
    results = []
    for spec in specs:
        increments = [delta(spec, c) for c in checks]
        total = sum(increments)
        result = {"spec": spec, "deltas": increments, "obstruction_sum": total,
                  "zero_sum_rejected_for_any_coefficient": total == 0,
                  "nonnegative_coefficient_rejected": not obstruction_screen([total], [(0, None)])["can_break_this_sum"],
                  "feature_bounded": spec["kind"] in ("phase_one", "origin_3ff8", "suffix_12121")}
        repaired = eleven_row_repair(spec, checks, stable)
        if repaired is not None:
            coefficient, offsets = repaired
            failures = []
            for f, s, p, word, following, bound in obligations:
                difference = offsets[p] - offsets[s] + coefficient * (feature(spec, p, following) - feature(spec, s, word))
                if difference > bound:
                    failures.append({"case": [f, s, p], "word": word, "following": following,
                                     "difference": str(difference), "bound": bound})
            cycle_failures = []
            if spec["kind"] in ADDITIVE:
                for i, cycle in enumerate(frozen["live_cycles"]):
                    gain = sum(letter_weight(spec, cycle["p"], source[1], b)
                               - letter_weight(spec, cycle["s"], source[0], a)
                               for source, a, target, b in cycle["edges"])
                    if gain > 0:
                        cycle_failures.append({"cycle_index": i, "feature_gain": gain})
            result["analytic_eleven_row_repair"] = {
                "coefficient": str(coefficient), "offsets": [[s, str(v)] for s, v in sorted(offsets.items())],
                "all_eleven_rows_tight": True, "uniform_lower_bound": str(min(offsets.values())),
                "admissible_word_inequalities_checked": len(obligations), "violations": len(failures),
                "first_violation": failures[0] if failures else None,
                "saved_cycles_checked": len(frozen["live_cycles"]) if spec["kind"] in ADDITIVE else 0,
                "positive_saved_cycles": cycle_failures,
                "universal_feasibility_proved": False,
            }
        results.append(result)
    phase_edges, edge_witness = set(), {}
    for f, s, p, word, following, bound in obligations:
        if s in active or p in active:
            continue
        edge = ((s, len(word) % 4), (p, len(following) % 4), bound)
        phase_edges.add(edge)
        edge_witness.setdefault(edge, (f, s, p, word))
    phase_result = negative_cycle(sorted(phase_edges))
    phase_archive = {"old_support_retained": True, "numeric_coefficients_used": False,
                     "full_phase_offset_family_refuted": phase_result["negative_cycle"] is not None}
    if phase_result["negative_cycle"] is not None:
        proof, summed = [], Counter()
        dummy = {("offset", s): Fraction(0) for s in stable}
        for source, target, bound in phase_result["negative_cycle"]:
            f, s, p, word = edge_witness[source, target, bound]
            r = min(r for (q, r), t in cones.items() if (q, t) == (s, p))
            checked = replay(word, [f, s, p, r], dummy, front, origin, control_domain)
            if (len(checked["word"]) % 4, len(checked["chain"][1]) % 4) != (source[1], target[1]):
                raise ValueError("refined-state edge has an invalid phase")
            summed[target] += 1
            summed[source] -= 1
            proof.append(checked)
        if any(summed.values()) or phase_result["total_bound"] >= 0:
            raise ValueError("refined offset contradiction does not telescope")
        phase_archive.update(negative_cycle=phase_result["negative_cycle"], total_bound=phase_result["total_bound"], checks=proof)
    else:
        phase_archive["finite_offsets"] = [[list(k), v] for k, v in sorted(phase_result["offsets"].items())]
        phase_archive["universal_feasibility_proved"] = False
    (HERE / "phase_refinement_obstruction.json").write_text(json.dumps(phase_archive, indent=2) + "\n")

    def summed_coordinates(rows):
        sums = Counter()
        for checked in rows:
            _, s, p, _ = checked["case"]
            for control, word, sign in ((s, checked["word"], -1), (p, checked["chain"][1], 1)):
                for (q, a), n in carry_counts(control, tuple(word)).items():
                    sums[control, q, a] += sign * n
        return sums

    carry_sums = summed_coordinates(checks)
    second_sums = summed_coordinates(phase_archive.get("checks", []))
    for result in results:
        result["second_obstruction_sum"] = sum(delta(result["spec"], c) for c in phase_archive.get("checks", []))
    null_cycles, positive_coordinates, pump = [], set(), None
    for i, cycle in enumerate(frozen["live_cycles"]):
        vector = Counter()
        for source, a, target, b in cycle["edges"]:
            vector[cycle["p"], source[1], b] += 1
            vector[cycle["s"], source[0], a] -= 1
        if any(vector[key[1:]] for key in support):
            continue
        null_cycles.append(i)
        positive_coordinates.update(key for key, value in vector.items() if value > 0)
        gain = sum(value for (control, q, a), value in vector.items() if (q, a) == (0, 0))
        if gain > 0 and pump is None:
            pumped = []
            letters = tuple(edge[1] for edge in cycle["edges"])
            for k in range(3):
                word = tuple(cycle["prefix"]) + letters * k + tuple(cycle["suffix"])
                checked = replay(word, [cycle[name] for name in ("f", "s", "p", "r")],
                                 {("offset", s): Fraction(0) for s in stable}, front, origin, control_domain)
                pumped.append({"repetitions": k, "word": word,
                               "feature_difference": delta({"kind": "zero_carry_zero"}, checked)})
            if any(pumped[k]["feature_difference"] != pumped[0]["feature_difference"] + k * gain for k in range(3)):
                raise ValueError("pumped word replay disagrees with the exact cycle gain")
            pump = {"cycle_index": i, "cycle": cycle, "new_feature_gain": gain,
                    "old_supported_coordinate_vector": {}, "independent_cycle_checker_passed": True,
                    "pumped_replays": pumped, "coverage": "the same full state is returned before the fixed accepting suffix"}
    surviving = [{"coordinate": key, "first_sum": carry_sums[key], "second_sum": second_sums[key]}
                 for key in sorted(carry_sums) if carry_sums[key] < 0 and second_sums[key] < 0
                 and key not in positive_coordinates]
    selected = next(r for r in results if r["spec"]["name"] == "carry_13_zero_at_39")
    coefficient = Fraction(selected["analytic_eleven_row_repair"]["coefficient"])
    offsets = {s: Fraction(value) for s, value in selected["analytic_eleven_row_repair"]["offsets"]}
    selected["same_point_satisfies_second_obstruction"] = all(
        offsets[c["case"][2]] - offsets[c["case"][1]] + coefficient * delta(selected["spec"], c) == c["bound"]
        for c in phase_archive.get("checks", []))

    def null_word_circuit(feature_specs):
        witnesses = {}
        for f, s, p, word, following, bound in obligations:
            if s in active or p in active:
                continue
            if any(feature(spec, p, following) != feature(spec, s, word) for spec in feature_specs):
                continue
            witnesses.setdefault((s, p, bound), (f, word))
        circuit = negative_cycle(sorted(witnesses))["negative_cycle"]
        if circuit is None:
            return {"refuted": False, "universal_feasibility_proved": False}
        proof, totals, offset_sum = [], [0] * len(feature_specs), Counter()
        for s, p, bound in circuit:
            f, word = witnesses[s, p, bound]
            r = min(r for (q, r), t in cones.items() if (q, t) == (s, p))
            checked = replay(word, [f, s, p, r], {("offset", q): Fraction(0) for q in stable},
                             front, origin, control_domain)
            increments = [delta(spec, checked) for spec in feature_specs]
            if any(increments):
                raise ValueError("a claimed feature-null word inequality is not null")
            totals = [a + b for a, b in zip(totals, increments)]
            offset_sum[p] += 1
            offset_sum[s] -= 1
            proof.append({"case": [f, s, p, r], "word": word, "following": checked["chain"][1],
                          "feature_deltas": increments, "bound": bound})
        if any(offset_sum.values()) or any(totals) or sum(c["bound"] for c in proof) >= 0:
            raise ValueError("null-feature circuit is not a strict symbolic contradiction")
        return {"refuted": True, "coefficient_domain": "arbitrary signed coefficients",
                "cycle": circuit, "feature_sums": totals, "bound_sum": sum(c["bound"] for c in proof),
                "accepting_witnesses": proof}

    for result in results:
        if result["obstruction_sum"] < 0:
            result["single_feature_family_null_word_screen"] = null_word_circuit([result["spec"]])
    nine_specs = [{"kind": "carry_coordinate", "control": c["coordinate"][0],
                   "carry": c["coordinate"][1], "letter": c["coordinate"][2]} for c in surviving]
    nine_screen = null_word_circuit(nine_specs)
    sources = ("extension_obstruction.py", "offset_subsystem.py", "witness_structure_obstruction.json",
               "phase_extension_verification.json", "sparse_quotient_input.json", "sparse_quotient.json")
    report = {"frozen_support_archived_as_infeasible": True, "new_coefficient_search_performed": False,
              "old_support_controls": sorted(active), "old_feature_sums": [[list(key), 0] for key in sorted(support)],
              "features": results, "all_controlled_four_bit_coordinate_sums":
              [[list(key), value] for key, value in sorted(carry_sums.items()) if value],
              "old_support_null_saved_cycles": null_cycles,
              "coordinates_passing_both_sums_and_all_old_null_saved_cycles": surviving,
              "joint_nine_coordinate_null_word_screen": nine_screen,
              "global_zero_carry_zero_pump_obstruction": pump,
              "phase_offset_extension_refuted": phase_archive["full_phase_offset_family_refuted"],
              "any_extended_family_proved_feasible": False,
              "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources}}
    (HERE / "extension_obstruction.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({"feature_sums": [[r["spec"]["name"], r["obstruction_sum"]] for r in results],
                      "phase_offset_extension_refuted": report["phase_offset_extension_refuted"],
                      "phase_cycle": phase_result.get("negative_cycle")}), flush=True)


if __name__ == "__main__":
    main()
