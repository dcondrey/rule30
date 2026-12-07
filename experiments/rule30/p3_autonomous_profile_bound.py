"""Exact small controls for an all-length autonomous-profile obstruction.

The theorem uses the positive leading bit of the original B orbit and
finite-state temporal periods, not a growing automaton-size census.
Only the known three-digit B cycle is replayed here.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


def original_b(value):
    return value ^ ((value << 1) | (value << 2)) ^ 1


def itinerary(value, digits):
    result = []
    for _ in range(digits):
        result.append(value & 3)
        value = (value >> 2) ^ ((value >> 1) | value)
    return result


def b_step(digits):
    # Arithmetic generator formulas, independent of integer B+Phi.
    state, result = "B", []
    for digit in digits:
        output = (-digit if state == "A" else digit + 1 if state == "B"
                  else 3 - digit) % 4
        result.append(output)
        state = "A" if output == 0 else "B" if output == 1 else "C"
    return result


def primitive_period(word):
    for period in range(1, len(word) + 1):
        if len(word) % period == 0 and all(word[i] == word[i % period]
                                         for i in range(len(word))):
            return period
    raise AssertionError("finite word must have its full length as a period")


def verify():
    value, current = 0, [0, 0, 0]
    orbit, leading = [], []
    for time in range(33):
        assert current == itinerary(value, 3)
        if time:
            assert value.bit_length() == 2 * time - 1
            leading.append({"time": time, "highest_one": value.bit_length() - 1})
        if time < 32:
            orbit.append(list(current))
            current = b_step(current)
            value = original_b(value)
    assert current == [0, 0, 0]
    assert len({tuple(row) for row in orbit}) == 32
    records = []
    for depth in (1, 2, 3):
        prefix_word = [tuple(row[:depth]) for row in orbit]
        last_digit_word = [row[depth - 1] for row in orbit]
        prefix_period = primitive_period(prefix_word)
        last_digit_period = primitive_period(last_digit_word)
        assert prefix_period >= depth + 1
        assert prefix_period & (prefix_period - 1) == 0
        records.append({"digits": depth, "prefix_orbit_period": prefix_period,
                        "last_digit_period": last_digit_period,
                        "autonomous_states_required_for_this_digit": last_digit_period})
    assert [record["prefix_orbit_period"] for record in records] == [4, 8, 32]
    assert [record["last_digit_period"] for record in records] == [4, 8, 32]
    for depth in range(1, 4):
        assert max(record["last_digit_period"] for record in records[:depth]) == records[depth - 1]["prefix_orbit_period"]
    return {"known_three_digit_zero_orbit": orbit, "cycle_return_time": 32,
            "independent_integer_itinerary_comparisons": 33,
            "positive_leading_bit_controls": leading,
            "primitive_output_period_controls": records}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-autonomous-profile-bound.md"
    result = {"schema": "rule30.p3-autonomous-profile-bound.v1",
              "verification": verify(),
              "proved": "For B zero-orbit prefix period P_m, P_m>=m+1. Any exact autonomous last-digit summaries through depth m require at least P_m states at some depth <=m.",
              "scope": "Temporal finite-state summaries with time-independent updates, exact for all times. Not a P3 runtime bound or a spatial-transducer memory bound.",
              "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, report)}}
    here.with_name("p3-autonomous-profile-bound.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "checked_orbit_period": 32,
                      "independent_comparisons": 33,
                      "digit_periods": [record["last_digit_period"] for record in
                                        result["verification"]["primitive_output_period_controls"]]}, indent=2))


if __name__ == "__main__":
    main()
