"""Exact local transport of first-return observables in itinerary coordinates.

J is the conjugated one-bit shift.  Its square is sigma g^{-1}, not sigma.
The Gamma inverse can be replaced by J after one further B action on its
even domain.  These identities preserve all infinite tails and charge the
changed exponent and required adjacent digits.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time

from p3_itinerary_return_classes import arithmetic_apply
from p3_itinerary_inverse import phi_prefix


PERMS = {"A": (0, 3, 2, 1), "B": (1, 2, 3, 0), "C": (3, 2, 1, 0)}
FOLLOW = ("A", "B", "C", "C")


def digit_list(value, count):
    assert value >= 0 and count >= 0
    if not count:
        return []
    value &= (1 << (2 * count)) - 1
    bits = bin(value)[2:].zfill(2 * count)
    return [int(bits[end - 2:end], 2) for end in range(len(bits), 0, -2)]


def from_digits(digits):
    return int("".join(map(str, reversed(digits))), 4) if digits else 0


def j_digit(current, next_low):
    assert current in range(4) and next_low in range(2)
    return (current >> 1) + 2 * (next_low ^ int(current != 0))


def j_prefix(value, digits):
    """Use at most 2*digits+1 input bits, with one final conversion."""
    assert value >= 0 and digits >= 0
    incoming = digit_list(value & ((1 << (2 * digits + 1)) - 1), digits + 1)
    return from_digits([j_digit(incoming[j], incoming[j + 1] & 1)
                        for j in range(digits)])


def gamma_prefix(value, digits):
    previous, output = 0, []
    for current in digit_list(value, digits):
        output.append((previous >> 1) + 2 * ((current & 1) ^ int(previous != 0)))
        previous = current
    return from_digits(output)


def gamma_inverse_prefix(value, digits):
    assert value % 2 == 0
    incoming = digit_list(value, digits + 1)
    previous_low, output = 0, []
    for j in range(digits):
        current = incoming[j]
        low = (current >> 1) ^ (previous_low | (current & 1))
        output.append(low + 2 * (incoming[j + 1] & 1))
        previous_low = low
    return from_digits(output)


def inverse_prefix(value, digits, state):
    previous = {"A": 0, "B": 1, "C": 3}[state]
    output = []
    for current in digit_list(value, digits):
        output.append(((-current) if previous == 0 else current - 1
                       if previous == 1 else 3 - current) % 4)
        previous = current
    return from_digits(output)


def inverse_j_cylinder(value, digits):
    """Return X-preimage prefix and its next low bit; X has root digit0 or3."""
    incoming = digit_list(value, digits)
    low = incoming[0] & 1 if incoming else 0
    output = []
    for current in incoming:
        output.append(low + 2 * (current & 1))
        low = (current >> 1) ^ (low | (current & 1))
    return from_digits(output), low


def jb_gamma_certificate():
    """Complete zero-delay Mealy proof of J B Gamma = identity.

    J needs the next B-output low bit.  That bit is computable here from
    the current original input's high bit and the known next B state;
    the next original digit's bits are unnecessary.
    """
    initial = (0, "B")
    queue, seen, rows = [initial], {initial: 0}, []
    for previous, state in queue:
        edges = []
        for current in range(4):
            encoded = (previous >> 1) + 2 * ((current & 1) ^ int(previous != 0))
            emitted = PERMS[state][encoded]
            assert emitted == ((-encoded) if state == "A" else encoded + 1
                               if state == "B" else 3 - encoded) % 4
            following = FOLLOW[emitted]
            next_low = PERMS[following][current >> 1] & 1
            d = current >> 1
            assert next_low == (((-d) if following == "A" else d + 1
                                 if following == "B" else 3 - d) % 4) & 1
            result = j_digit(emitted, next_low)
            assert result == current
            # The high bit of the next Gamma input can be either value;
            # both produce the same required next B-output low bit.
            assert all((PERMS[following][(current >> 1) + 2 * b] & 1) == next_low
                       for b in range(2))
            nxt = (current, following)
            if nxt not in seen:
                seen[nxt] = len(queue)
                queue.append(nxt)
            edges.append({"input": current, "output": result, "next": seen[nxt]})
        rows.append({"state": [previous, state], "edges": edges})
    return {"states": len(rows), "edges": 4 * len(rows), "rows": rows}


def verify():
    started = time.monotonic()
    local_cancellation = []
    for previous_low in range(2):
        for low_z in range(2):
            for high_z in range(2):
                for next_low_z in range(2):
                    low_y = high_z ^ (previous_low | low_z)
                    recovered_low = low_y ^ (previous_low | low_z)
                    recovered_high = next_low_z ^ (low_z | recovered_low)
                    expected = j_digit(low_z + 2 * high_z, next_low_z)
                    assert recovered_low + 2 * recovered_high == expected
                    local_cancellation.append([previous_low, low_z, high_z, next_low_z, expected])
    square_table = []
    for current in range(4):
        for following in range(4):
            first = j_digit(current, following & 1)
            twice = j_digit(first, following >> 1)
            inverse = ((-following) if current == 0 else following - 1
                       if current == 1 else 3 - following) % 4
            assert twice == inverse
            square_table.append([current, following, twice])
    assert j_prefix(j_prefix(1, 3), 2) == 3 and 1 >> 2 == 0
    root_corrections = {state: [PERMS[state].index(PERMS["A"][d]) for d in range(4)]
                        for state in "ABC"}
    assert root_corrections == {"A": [0, 1, 2, 3], "B": [3, 2, 1, 0],
                                "C": [3, 0, 1, 2]}
    prefix_controls = []
    for value in (0, 2, 6, 12, 42, 200, 51424):
        recovered = gamma_inverse_prefix(value, 4)
        expected = j_prefix(value, 4)
        for state in "ABC":
            result = inverse_prefix(recovered, 4, state)
            wanted = (expected & ~3) + root_corrections[state][expected & 3]
            assert result == wanted
        assert gamma_inverse_prefix(value, 4) == j_prefix(arithmetic_apply("B", value, 5), 4)
        prefix_controls.append({"even_input": value, "J_output_mod256": expected})
    coordinate_controls = []
    for value in (0, 1, 2, 3, 5, 12, 42, 200, 51424):
        encoded = phi_prefix(value, 5)
        assert j_prefix(encoded, 4) == phi_prefix(value >> 1, 4)
        source, next_low = inverse_j_cylinder(value, 4)
        assert source & 3 in (0, 3)
        assert j_prefix(source + (next_low << 8), 4) == value & 255
        coordinate_controls.append({"original_integer": value, "encoded_mod1024": encoded})
    guarded = []
    for value in (0, 3, 4, 7, 12, 15, 100, 103):
        for exponent in (0, 1, 2, 5):
            left = j_prefix(arithmetic_apply("C" * exponent, value, 5), 4)
            right = arithmetic_apply("B" * exponent, j_prefix(value, 4), 4)
            assert left == right
            guarded.append({"input": value, "exponent": exponent, "output_mod256": left})
    outside = {"input": 1,
               "JC_mod256": j_prefix(arithmetic_apply("C", 1, 5), 4),
               "BJ_mod256": arithmetic_apply("B", j_prefix(1, 4), 4)}
    assert outside["JC_mod256"] == 85 and outside["BJ_mod256"] == 255
    returns = []
    for exponent in (0, 1, 2, 3, 5):
        even_b = arithmetic_apply("B" * (2 * exponent), 0, 5)
        odd_b = arithmetic_apply("B" * (2 * exponent + 1), 0, 5)
        ca, ac = j_prefix(odd_b, 4), j_prefix(even_b, 4)
        assert ca == arithmetic_apply("CA" * exponent, 0, 4)
        assert ac == arithmetic_apply("AC" * exponent, 0, 4)
        assert (4 * ca) & 255 == arithmetic_apply("CB" * exponent, 0, 4)
        assert even_b & 255 == arithmetic_apply("BC" * exponent, 0, 4)
        returns.append({"exponent": exponent, "B_even_mod1024": even_b,
                        "B_odd_mod1024": odd_b, "CA_mod256": ca, "AC_mod256": ac})
    return {"local_cancellation_cases": local_cancellation, "J_square_local_inverse_table": square_table,
            "J_square_is_not_shift": {"input": 1, "J_squared": 3, "shift": 0},
            "inverse_generator_root_corrections": root_corrections,
            "gamma_inverse_prefix_controls": prefix_controls,
            "JB_Gamma_identity_certificate": jb_gamma_certificate(),
            "shift_coordinate_controls": coordinate_controls,
            "guarded_C_B_power_controls": guarded, "outside_guard_counterexample": outside,
            "all_four_return_power_controls": returns,
            "elapsed_seconds": time.monotonic() - started}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    paths = [here, here.with_name("p3_itinerary_return_classes.py"),
             here.with_name("p3_itinerary_inverse.py"),
             root / "docs/rule30/RESULTS-p3-local-branch-transport.md"]
    result = {"schema": "rule30.p3-local-branch-transport.v1",
              "status": "Exact local cancellation and guarded transports; changed powers remain charged",
              "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in paths},
              "all_four_first_return_zero_powers_reduced_to_B_powers": True,
              "uniform_fast_B_power_algorithm_proved": False,
              "sublinear_singleton_algorithm_proved": False}
    here.with_name("p3-local-branch-transport.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "local_cancellation_cases": 16,
                      "square_inverse_cases": 16,
                      "JB_Gamma_states": result["verification"]["JB_Gamma_identity_certificate"]["states"],
                      "guarded_power_controls": 32, "four_return_exponents": 5,
                      "seconds": result["verification"]["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
