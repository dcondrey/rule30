"""Bounded exact certificates for two-time high-bit transparency at a rise.

The all-length induction is in RESULTS-p3-rise-chain-transparency.md.
No actual temporal orbit is generated here: the four whole-ray controls
are checked from an existing finite cascade certificate.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-rise-chain-transparency.md"
ARTIFACT = Path(__file__).with_name("p3-rise-chain-transparency.json")
RAW_PAIRS = {(0, 0), (1, 2), (2, 2), (3, 2)}
ACTUAL_PAIRS = {(0, 0), (1, 2), (2, 2)}


def raw_digit(state, digit):
    """Arithmetic permutations, independent of the bitplane equations."""
    if state not in range(3) or digit not in range(4):
        raise ValueError("state in 0..2 and digit in 0..3 required")
    return (-digit if state == 0 else digit + 1 if state == 1 else 3 - digit) % 4


def following(digit):
    if digit not in range(4):
        raise ValueError("digit in 0..3 required")
    return 0 if digit == 0 else 1 if digit == 1 else 2


def max_chain(predecessor_word, entering_low):
    """Check a SUPPLIED word; do not claim it is an actual orbit history.

    The first digit is at time a+1. An odd length permits K=(len+1)//2
    candidate guards. Return the length of the maximal accepted prefix.
    Empty input certifies no guards. Invalid digit/length inputs raise.
    """
    if (entering_low not in (0, 1)
            or any(w not in range(4) for w in predecessor_word)
            or (predecessor_word and len(predecessor_word) % 2 == 0)):
        raise ValueError("binary entering low and odd-length digit word required")
    if not predecessor_word:
        return {"guards": 0, "skipped_steps": 0, "digits_read": 0}
    first = predecessor_word[0]
    if (first & 1) or entering_low ^ int(first != 0) != 1:
        return {"guards": 0, "skipped_steps": 0, "digits_read": 1}
    guards, read = 1, 1
    for index in range(1, len(predecessor_word), 2):
        read += 2
        if tuple(predecessor_word[index:index + 2]) not in RAW_PAIRS:
            break
        guards += 1
    return {"guards": guards, "skipped_steps": 2 * guards, "digits_read": read}


def literal_guard_prefix(predecessor_word, entering_low):
    """Independent low recurrence retaining every supplied fine-time digit."""
    low, guards = entering_low, 0
    for index, word_digit in enumerate(predecessor_word):
        low ^= int(word_digit != 0)
        if index % 2 == 0:
            if (word_digit & 1) or low != 1:
                break
            guards += 1
    return guards


def verify_saved_rays():
    path = ROOT / "experiments/rule30/p3-b-two-channel-block.json"
    data = json.loads(path.read_text())
    inherited_hashes = {}
    for filename, expected in data["source_sha256"].items():
        actual = hashlib.sha256((path.parent / filename).read_bytes()).hexdigest()
        assert actual == expected, filename
        inherited_hashes[filename] = actual
    saved = {entry["B_exponent"]: entry for entry in
             data["verification"]["actual_seed_ray_certificates"]}
    checked_edges, checked_letters = 0, 0
    for exponent in (2, 4, 6, 8):
        entry = saved[exponent]
        rows = entry["rows"]
        assert rows[0]["carrier"] == [1] * exponent
        assert len(rows) == entry["transient"] + entry["state_period"]
        for index, row in enumerate(rows):
            digit, next_carrier = 0, []
            for state in row["carrier"]:
                digit = raw_digit(state, digit)
                next_carrier.append(following(digit))
                checked_letters += 1
            assert digit == row["output_digit"]
            assert next_carrier == row["next_carrier"]
            target = index + 1 if index + 1 < len(rows) else entry["transient"]
            assert next_carrier == rows[target]["carrier"]
            checked_edges += 1
        outputs = [r["output_digit"] for r in rows]
        assert outputs[:entry["transient"]] == entry["output_prefix"]
        assert outputs[entry["transient"]:] == entry["output_period"]

    def digit(exponent, index):
        entry = saved[exponent]
        prefix, cycle = entry["output_prefix"], entry["output_period"]
        return (prefix[index] if index < len(prefix)
                else cycle[(index - len(prefix)) % len(cycle)])

    periods = {2: [2], 4: [0, 3], 6: [2, 3, 3, 2]}
    for exponent, cycle in periods.items():
        # The saved edge closure, plus these common-period comparisons,
        # proves the whole-ray spelling rather than a finite match alone.
        entry = saved[exponent]
        assert len(cycle) == entry["state_period"]
        for j in range(entry["transient"] + 2 * len(cycle)):
            assert digit(exponent, j) == cycle[j % len(cycle)]
    assert saved[8]["output_prefix"] == [0, 0, 3]
    assert saved[8]["output_period"] == [0, 3, 3, 2]

    # Four-phase scan on the supplied B^4 ray: Z=0 makes A_i=D_i+A_prev.
    carry, middle = 1, []
    for old_low in (0, 1, 0, 1):
        carry ^= old_low
        middle.append(carry)
    assert carry == 1 and middle == [1, 0, 0, 1]
    comparison = []
    for time, low_prefix in ((0, [1, 1]), (4, middle[:2])):
        rho = [low_prefix[0], low_prefix[1] & (1 ^ low_prefix[0])]
        old = [0, 0] if time == 0 else [digit(4, j) for j in range(2)]
        gray = [(d & 1) ^ (d >> 1) for d in old]
        comparison.append({"old_time": time, "old_gray_prefix": gray,
                           "intermediate_low_prefix": low_prefix,
                           "rise_prefix": rho,
                           "high_site1_after_two": digit(time + 2, 1) >> 1,
                           "high_site1_after_four": digit(time + 4, 1) >> 1})
    assert [r["old_gray_prefix"] for r in comparison] == [[0, 0], [0, 0]]
    assert [r["rise_prefix"] for r in comparison] == [[1, 0], [1, 0]]
    assert [r["high_site1_after_two"] for r in comparison] == [1, 1]
    assert [r["high_site1_after_four"] for r in comparison] == [1, 0]
    return {"saved_artifact": str(path.relative_to(ROOT)),
            "checked_cascade_edges": checked_edges,
            "checked_saved_local_actions": checked_letters,
            "new_temporal_orbits_generated": 0,
            "saved_source_hashes_checked": inherited_hashes,
            "B4_gray_scan_period": middle, "B4_gray_scan_return_carry": carry,
            "actual_prefix_comparison": comparison}


def verify():
    single_guard = []
    for digit, middle_previous, final_previous in itertools.product(range(4), repeat=3):
        middle = raw_digit(following(middle_previous), digit)
        final = raw_digit(following(final_previous), middle)
        # Complete local bitplane relation, using independent permutations.
        assert (middle & 1) == (digit & 1) ^ int(middle_previous != 0)
        assert (middle >> 1) == (digit >> 1) ^ ((middle_previous >> 1) | (digit & 1))
        if middle & 1 and not (middle_previous & 1):
            assert (final >> 1) == (digit >> 1)
            single_guard.append([digit, middle_previous, final_previous, middle, final])

    origins = []
    for name, state in (("B", 1), ("C", 2)):
        for digit in range(4):
            final = raw_digit(state, raw_digit(state, digit))
            assert (final >> 1) == (digit >> 1) ^ int(name == "B")
            origins.append([name, digit, final])
        first = raw_digit(state, 0)
        assert first == (1 if name == "B" else 3)
        assert following(first) == state and first & 1

    first_checks = []
    for low, w in itertools.product(range(2), range(4)):
        actual_low = low ^ int(w != 0)
        predicted = not (w & 1) and low ^ int(w != 0) == 1
        assert bool(predicted) == (actual_low == 1 and not (w & 1))
        first_checks.append([low, w, bool(predicted)])

    pairs, actual_pairs, pullbacks = [], [], []
    for previous, checked in itertools.product(range(4), repeat=2):
        low = 1 ^ int(previous != 0) ^ int(checked != 0)
        accepted = low == 1 and not (checked & 1)
        assert accepted == ((previous, checked) in RAW_PAIRS)
        if accepted:
            pairs.append([previous, checked])
            controlling_digits = [z for z in range(4)
                                  if raw_digit(following(z), previous) == checked]
            if controlling_digits:
                actual_pairs.append([previous, checked])
            pullbacks.append({"pair": [previous, checked],
                              "second_left_output_digits": controlling_digits})
    assert {tuple(p) for p in actual_pairs} == ACTUAL_PAIRS
    assert pullbacks == [
        {"pair": [0, 0], "second_left_output_digits": [0]},
        {"pair": [1, 2], "second_left_output_digits": [1, 2, 3]},
        {"pair": [2, 2], "second_left_output_digits": [0]},
        {"pair": [3, 2], "second_left_output_digits": []}]
    transition_table = [[raw_digit(state, digit) for digit in range(4)] for state in range(3)]
    assert all(raw_digit(state, 2) != 0 for state in range(3))
    assert all(raw_digit(state, 3) != 2 for state in range(3))
    # Complete three-time check of the only possible descending checked pair.
    forbidden_descents = 0
    for intermediate, state1, state2 in itertools.product(range(4), range(3), range(3)):
        if raw_digit(state1, 2) == intermediate and raw_digit(state2, intermediate) == 0:
            assert (intermediate, 0) not in RAW_PAIRS
            forbidden_descents += 1

    words = [([], 0), ([0], 1), ([2], 0), ([1], 0),
             ([0, 0, 0, 1, 2, 2, 2], 1), ([2, 1, 2, 3, 2], 0),
             ([0, 0, 0, 2, 0], 1), ([2, 0, 0], 0)]
    word_controls = []
    for word, low in words:
        result = max_chain(word, low)
        assert result["guards"] == literal_guard_prefix(word, low)
        word_controls.append({"supplied_word": word, "entering_low": low, **result})
    invalid_rejected = 0
    for word, low in (([0, 0], 0), ([4], 0), ([0], 2)):
        try:
            max_chain(word, low)
        except ValueError:
            invalid_rejected += 1
        else:
            raise AssertionError("invalid chain accepted")

    rays = verify_saved_rays()
    sources = [Path(__file__).resolve(), REPORT,
               ROOT / "experiments/rule30/p3-b-two-channel-block.json",
               ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-two-affine-scans.md",
               ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-two-time-rise-reset.md",
               ROOT / "docs/rule30/RESULTS-p3/RESULTS-p3-actual-b-query.md"]
    return {"status": "PASS", "date": "2026-09-14",
            "scope": "Exact supplied-word guard certificate for B/C high-bit chains; actual predecessor construction and earlier endpoint remain charged; no P3 work contraction",
            "complete_local_two_step_assignments": 64,
            "qualifying_single_guard_cases": single_guard,
            "origin_controls": origins, "complete_first_guard_cases": first_checks,
            "complete_pair_assignments": 16, "raw_pair_language": pairs,
            "actual_pair_language": actual_pairs, "actual_driver_pullbacks": pullbacks,
            "complete_digit_transition_table": transition_table,
            "checked_symbol_language": "0*2*",
            "complete_descending_checked_seams": 36,
            "two_step_descents_rejected_by_guard": forbidden_descents,
            "supplied_word_controls": word_controls, "invalid_inputs_rejected": invalid_rejected,
            "saved_ray_controls": rays,
            "certificate_cost": "K guards read at most 2K-1 supplied predecessor digits; O(K) local Boolean operations plus indexing. Actual word construction is not provided.",
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in sources}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="read-only comparison with saved artifact")
    args = parser.parse_args()
    result = verify()
    if args.check:
        assert json.loads(ARTIFACT.read_text()) == result
    else:
        ARTIFACT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "artifact": str(ARTIFACT),
                      "read_only": args.check, "local_assignments": 64,
                      "saved_local_actions": result["saved_ray_controls"]["checked_saved_local_actions"],
                      "new_temporal_orbits_generated": 0}))
