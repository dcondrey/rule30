"""Certified triangular normal forms for finite H orbits.

This is exact powering after a paid, width-dependent construction. It does
not construct the growing singleton core in sublinear time.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import time

from p3_dyadic_sections import independent_center


def h(x):
    return (x >> 2) ^ ((x >> 1) | x)


def c(x):
    return x ^ ((x << 1) | (x << 2)) ^ (3 - 2 * (x & 1))


def period_upper_bound(width):
    return 1 if width <= 3 else 1 << ((width + 5) // 7)


def at(column, t):
    start, period = column["start"], column["period"]
    index = t if t < start else start + (t - start) % period
    return int(column["bits"][index])


ZERO = {"start": 0, "period": 1, "bits": "0"}


def normal_form(x):
    """Top-down unary lifts, retaining every transient rather than extrapolating."""
    assert x >= 0
    columns = []
    work = {"unary_monodromy_steps": 0, "literal_column_steps": 0}
    for coordinate in range(x.bit_length() - 1, -1, -1):
        v = columns[-1] if columns else ZERO
        u = columns[-2] if len(columns) >= 2 else ZERO
        start, period = v["start"], v["period"]
        monodromy = [0, 1]
        for t in range(start, start + period):
            a, b = at(u, t), at(v, t)
            monodromy = [a ^ (b | value) for value in monodromy]
            work["unary_monodromy_steps"] += 2
        resets = monodromy[0] == monodromy[1]
        following_start = start + period if resets else start
        following_period = period * (2 if monodromy == [1, 0] else 1)
        initial = (x >> coordinate) & 1
        value, bits = initial, []
        for t in range(following_start + following_period):
            bits.append(str(value))
            value = at(u, t) ^ (at(v, t) | value)
            work["literal_column_steps"] += 1
        assert value == int(bits[following_start])
        columns.append({"coordinate": coordinate, "initial": initial,
                        "start": following_start, "period": following_period,
                        "monodromy": monodromy, "bits": "".join(bits)})
    return {"initial_integer": str(x), "width": x.bit_length(),
            "columns_high_first": columns,
            "certified_start": columns[-1]["start"] if columns else 0,
            "primitive_period": columns[-1]["period"] if columns else 1,
            "period_bound": period_upper_bound(x.bit_length()),
            "stored_bits": sum(len(col["bits"]) for col in columns),
            "construction_work": work}


def verify_normal_form(certificate):
    """Check local recurrences and the entire periodic seam, not runtime fits."""
    x = int(certificate["initial_integer"])
    width = certificate["width"]
    assert x >= 0 and width == x.bit_length()
    columns = certificate["columns_high_first"]
    assert len(columns) == width
    checked_steps = monodromy_steps = 0
    for index, col in enumerate(columns):
        coordinate = width - index - 1
        assert col["coordinate"] == coordinate
        assert col["initial"] == (x >> coordinate) & 1
        assert col["bits"] and set(col["bits"]) <= {"0", "1"}
        assert int(col["bits"][0]) == col["initial"]
        v = columns[index - 1] if index else ZERO
        u = columns[index - 2] if index >= 2 else ZERO
        start, period = v["start"], v["period"]
        monodromy_steps += 2 * period
        # Independently evaluate the two possible entering bits.
        image = []
        for incoming in (0, 1):
            y = incoming
            for t in range(start, start + period):
                y = at(u, t) ^ (at(v, t) | y)
            image.append(y)
        assert image == col["monodromy"]
        assert col["start"] == start + (period if image[0] == image[1] else 0)
        assert col["period"] == period * (2 if image == [1, 0] else 1)
        assert len(col["bits"]) == col["start"] + col["period"]
        for t in range(len(col["bits"])):
            assert at(col, t + 1) == at(u, t) ^ (at(v, t) | at(col, t))
            checked_steps += 1
    start = columns[-1]["start"] if columns else 0
    period = columns[-1]["period"] if columns else 1
    assert certificate["certified_start"] == start
    assert certificate["primitive_period"] == period
    assert certificate["period_bound"] == period_upper_bound(width)
    assert period <= period_upper_bound(width)
    assert start <= max(0, width - 1) * period
    assert certificate["stored_bits"] == sum(len(col["bits"]) for col in columns)
    assert certificate["construction_work"] == {
        "unary_monodromy_steps": monodromy_steps,
        "literal_column_steps": checked_steps}
    return checked_steps


def power(certificate, t):
    assert t >= 0
    bits = "".join(str(at(column, t)) for column in certificate["columns_high_first"])
    return int(bits, 2) if bits else 0


def uniform_power(x, t):
    """Use the proved uniform iterate identity; charge every remaining H step."""
    assert x >= 0 and t >= 0
    width = x.bit_length()
    period = period_upper_bound(width)
    start = max(0, width - 1) * period
    reduced = t if t < start else start + (t - start) % period
    result = x
    for _ in range(reduced):
        result = h(result)
    return result, {"uniform_start": start, "uniform_period": period,
                    "H_updates": reduced}


def exact_orbit(x, cap=1000):
    seen, orbit = {}, []
    while x not in seen:
        assert len(orbit) < cap
        seen[x] = len(orbit)
        orbit.append(x)
        x = h(x)
    start = seen[x]
    return {"states": orbit, "transient": start, "period": len(orbit) - start}


def seed_witness(length):
    x = 0
    for _ in range(length):
        x = c(x)
    orbit = exact_orbit(x)
    states, start, period = orbit["states"], orbit["transient"], orbit["period"]
    assert x.bit_length() == 2 * length
    if length == 6:
        n, k, bit_index = 11, 5, 0
        incorrect_index = k % period
        shortcut = "discard transient and replace k by k mod P"
    else:
        assert length == 10
        n, k, bit_index = 18, 8, 1
        assert k < start
        incorrect_index = start + (k - start) % period
        shortcut = "extend the eventual cycle backward before its certified start"
    correct = (states[k] >> bit_index) & 1
    incorrect = (states[incorrect_index] >> bit_index) & 1
    assert correct != incorrect
    assert correct == independent_center(n)
    return {"C_power": length, "initial_integer": str(x), "width": x.bit_length(),
            "exact_orbit": orbit, "actual_center_query": n, "H_steps": k,
            "requested_bit": bit_index, "incorrect_shortcut": shortcut,
            "incorrect_time_index": incorrect_index,
            "correct_integer": states[k], "incorrect_integer": states[incorrect_index],
            "correct_center_bit": correct, "incorrect_bit": incorrect}


def local_certificates():
    unary = []
    for u in range(2):
        for v in range(2):
            outputs = [u ^ (v | z) for z in range(2)]
            unary.append({"u": u, "v": v, "outputs": outputs})
            assert (outputs[0] == outputs[1]) == bool(v)
    identity = []
    for f in range(2):
        for g in range(2):
            agrees = (1 ^ (f | g)) == (f ^ g)
            assert agrees == (f == g == 1)
            identity.append({"f": f, "g": g, "agrees": agrees})
    # The backward temporal-column rule has exactly one predecessor for
    # every ordered target pair, at arbitrary P. These tiny periodic words
    # validate its cyclic shift orientation without enumerating H states.
    inversion_checks = 0
    for period in (1, 2, 3):
        mask = (1 << period) - 1
        for v in range(1 << period):
            for z in range(1 << period):
                shifted_z = (z >> 1) | ((z & 1) << (period - 1))
                u = shifted_z ^ (v | z)
                for t in range(period):
                    assert ((z >> ((t + 1) % period)) & 1) == (
                        ((u >> t) & 1) ^ (((v >> t) & 1) | ((z >> t) & 1)))
                assert not (u & ~mask)
                inversion_checks += 1
    return {"unary_maps": unary, "seven_spacing_boolean_identity": identity,
            "periodic_column_inversions": inversion_checks}


def verify():
    started = time.monotonic()
    witnesses = [seed_witness(length) for length in (6, 10)]
    certificates, local_steps, forward_controls = [], 0, 0
    for x in (0, 1, 222, 3204, 820716):
        cert = normal_form(x)
        local_steps += verify_normal_form(cert)
        current = x
        for t in range(33):
            assert power(cert, t) == current
            # An independent single-gate scan also verifies the integer step.
            scan = sum((((current >> (j + 2)) & 1) ^ (
                ((current >> (j + 1)) & 1) | ((current >> j) & 1))) << j
                       for j in range(current.bit_length()))
            assert scan == h(current)
            current = scan
            forward_controls += 1
        cert["example_large_time"] = str(10 ** 30)
        cert["certified_value_at_large_time"] = str(power(cert, 10 ** 30))
        uniform_result, uniform_cost = uniform_power(x, 10 ** 30)
        assert uniform_result == power(cert, 10 ** 30)
        cert["uniform_power_large_time_control"] = uniform_cost
        certificates.append(cert)
    rejected = []
    for field in ("initial", "period", "bits"):
        bad = copy.deepcopy(certificates[-1])
        col = bad["columns_high_first"][-1]
        if field == "initial":
            col[field] ^= 1
        elif field == "period":
            col[field] *= 2
        else:
            at_index = col["start"]
            bits = list(col[field]); bits[at_index] = str(1 - int(bits[at_index]))
            col[field] = "".join(bits)
        try:
            verify_normal_form(bad)
        except AssertionError:
            rejected.append(field)
        else:
            raise AssertionError("corrupt certificate accepted")
    return {"local_certificates": local_certificates(),
            "all_time_column_certificates": certificates,
            "checked_local_time_edges": local_steps,
            "direct_integer_controls": forward_controls,
            "actual_core_shortcut_counterexamples": witnesses,
            "rejected_corruptions": rejected,
            "elapsed_seconds": time.monotonic() - started}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-triangular-core-power.md"
    paths = [here, here.with_name("p3_dyadic_sections.py"), report]
    result = {"schema": "rule30.p3-triangular-core-power.v1",
              "status": "All-length cycle bounds and exact paid normal form; no sublinear singleton algorithm",
              "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in paths},
              "uniform_polynomial_transient_proved": False,
              "uniform_polynomial_period_proved": False,
              "sublinear_singleton_algorithm_proved": False,
              "period_exclusion_proved": False}
    here.with_name("p3-triangular-core-power.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "normal_forms": 5,
                      "local_edges": result["verification"]["checked_local_time_edges"],
                      "counterexamples": 2,
                      "seconds": result["verification"]["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
