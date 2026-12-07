"""Exact direct/Gray two-affine-scan factorization of the itinerary B map.

This refines the structure of the already saved bitplane equations.
It is not a new time-step complexity bound or a B-power query algorithm.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def raw_B(digits, state=1):
    """Independent arithmetic permutations, with fixed initial B state."""
    output = []
    for digit in digits:
        if digit not in range(4):
            raise ValueError("digits must be in 0..3")
        out = ((-digit) if state == 0 else digit + 1 if state == 1 else 3 - digit) % 4
        output.append(out)
        state = 0 if out == 0 else 1 if out == 1 else 2
    return output, state


def equal_binary_fields(left, right):
    if len(left) != len(right) or any(x not in (0, 1) for x in (*left, *right)):
        raise ValueError("equal-length binary fields are required")


def high_scan(H, D):
    """First direct half: affine in H for fixed old low field D."""
    equal_binary_fields(H, D)
    previous_Q, result = 0, []
    for h, d in zip(H, D):
        q = h ^ d ^ ((1 ^ d) & previous_Q)
        result.append(q)
        previous_Q = q
    return result


def inverse_high_scan(Q, D):
    equal_binary_fields(Q, D)
    previous_Q, result = 0, []
    for q, d in zip(Q, D):
        result.append(q ^ d ^ ((1 ^ d) & previous_Q))
        previous_Q = q
    return result


def low_scan(D, Q):
    """Second direct half: affine in D for fixed new high field Q."""
    equal_binary_fields(D, Q)
    previous_P, previous_Q, result = 1, 0, []
    for d, q in zip(D, Q):
        p = d ^ previous_Q ^ ((1 ^ previous_Q) & previous_P)
        result.append(p)
        previous_P, previous_Q = p, q
    return result


def inverse_low_scan(P, Q):
    equal_binary_fields(P, Q)
    previous_P, previous_Q, result = 1, 0, []
    for p, q in zip(P, Q):
        result.append(p ^ previous_Q ^ ((1 ^ previous_Q) & previous_P))
        previous_P, previous_Q = p, q
    return result


def direct_scans(D, H):
    Q = high_scan(H, D)
    return low_scan(D, Q), Q


def direct_inverse(P, Q):
    D = inverse_low_scan(P, Q)
    return D, inverse_high_scan(Q, D)


def to_gray(D, H):
    equal_binary_fields(D, H)
    return list(D), [d ^ h for d, h in zip(D, H)]


def from_gray(U, Z):
    equal_binary_fields(U, Z)
    return list(U), [u ^ z for u, z in zip(U, Z)]


def gray_low_scan(U, Z):
    """First Gray half: affine in U for fixed old Gray field Z."""
    equal_binary_fields(U, Z)
    previous_Z, previous_Uprime, result = 0, 1, []
    for u, z in zip(U, Z):
        uprime = u ^ previous_Z ^ ((1 ^ previous_Z) & previous_Uprime)
        result.append(uprime)
        previous_Z, previous_Uprime = z, uprime
    return result


def inverse_gray_low_scan(Uprime, Z):
    equal_binary_fields(Uprime, Z)
    previous_Z, previous_Uprime, result = 0, 1, []
    for uprime, z in zip(Uprime, Z):
        result.append(uprime ^ previous_Z ^ ((1 ^ previous_Z) & previous_Uprime))
        previous_Z, previous_Uprime = z, uprime
    return result


def gray_high_scan(Z, Uprime):
    """Second Gray half: affine in Z for fixed new low field Uprime."""
    equal_binary_fields(Z, Uprime)
    # These two fictitious zeros give the correct root coefficient1.
    previous_Uprime, previous_Zprime, result = 0, 0, []
    for z, uprime in zip(Z, Uprime):
        zprime = z ^ (uprime & (1 ^ previous_Uprime)) ^ (uprime & previous_Zprime)
        result.append(zprime)
        previous_Uprime, previous_Zprime = uprime, zprime
    return result


def inverse_gray_high_scan(Zprime, Uprime):
    equal_binary_fields(Zprime, Uprime)
    previous_Uprime, previous_Zprime, result = 0, 0, []
    for zprime, uprime in zip(Zprime, Uprime):
        result.append(zprime ^ (uprime & (1 ^ previous_Uprime)) ^ (uprime & previous_Zprime))
        previous_Uprime, previous_Zprime = uprime, zprime
    return result


def gray_scans(U, Z):
    Uprime = gray_low_scan(U, Z)
    return Uprime, gray_high_scan(Z, Uprime)


def gray_inverse(Uprime, Zprime):
    Z = inverse_gray_high_scan(Zprime, Uprime)
    return inverse_gray_low_scan(Uprime, Z), Z


def local_readout(u, z, bit):
    if u not in (0, 1) or z not in (0, 1) or bit not in (0, 1):
        raise ValueError("binary inputs and selected bit are required")
    return u if bit == 0 else u ^ z


def verify():
    raw_local = []
    for previous_P, previous_Q, d, h in itertools.product((0, 1), repeat=4):
        incoming_digit = previous_P | (previous_Q << 1)
        state = 0 if incoming_digit == 0 else 1 if incoming_digit == 1 else 2
        raw, _ = raw_B([d | (h << 1)], state)
        q = h ^ d ^ ((1 ^ d) & previous_Q)
        p = d ^ previous_Q ^ ((1 ^ previous_Q) & previous_P)
        assert raw == [p | (q << 1)]
        # This exact invariant transports the Gray first-scan seam.
        assert (p | q) == (p | (d ^ h))
        raw_local.append([previous_P, previous_Q, d, h, p, q])

    compatible_gray = []
    for previous_P, previous_Q, previous_Z, d, h in itertools.product((0, 1), repeat=5):
        if (previous_P | previous_Q) != (previous_P | previous_Z):
            continue
        old_z = d ^ h
        new_u = d ^ previous_Z ^ ((1 ^ previous_Z) & previous_P)
        previous_new_z = previous_P ^ previous_Q
        new_z = old_z ^ (new_u & (1 ^ previous_P)) ^ (new_u & previous_new_z)
        state = 0 if (previous_P | (previous_Q << 1)) == 0 else 1 if (previous_P | (previous_Q << 1)) == 1 else 2
        raw, _ = raw_B([d | (h << 1)], state)
        assert raw == [new_u | ((new_u ^ new_z) << 1)]
        compatible_gray.append([previous_P, previous_Q, previous_Z, d, h, new_u, new_z])
    assert len(compatible_gray) == 24

    origin = []
    for digit in range(4):
        D, H = [digit & 1], [digit >> 1]
        P, Q = direct_scans(D, H)
        Uprime, Zprime = gray_scans(*to_gray(D, H))
        assert (P, Q) == from_gray(Uprime, Zprime)
        assert P[0] | (Q[0] << 1) == (digit + 1) % 4
        origin.append({"input": digit, "direct_output": P[0] | (Q[0] << 1),
                       "gray_output": [Uprime[0], Zprime[0]]})

    # Complete eight-input-bit prefixes, no temporal orbit enumeration.
    prefix_checks = 0
    for digits in itertools.product(range(4), repeat=4):
        D, H = [d & 1 for d in digits], [d >> 1 for d in digits]
        P, Q = direct_scans(D, H)
        raw, _ = raw_B(digits)
        assert raw == [p | (q << 1) for p, q in zip(P, Q)]
        assert direct_inverse(P, Q) == (D, H)
        U, Z = to_gray(D, H)
        Uprime, Zprime = gray_scans(U, Z)
        assert from_gray(Uprime, Zprime) == (P, Q)
        assert gray_inverse(Uprime, Zprime) == (U, Z)
        prefix_checks += 1
    assert prefix_checks == 256

    nonaffine_outputs, nonaffine_gray_outputs = [], []
    for digit in range(4):
        raw, _ = raw_B([digit, 0])
        nonaffine_outputs.append(raw[0] | (raw[1] << 2))
        gray_digits = [(d & 1) | (((d & 1) ^ (d >> 1)) << 1) for d in raw]
        nonaffine_gray_outputs.append(gray_digits[0] | (gray_digits[1] << 2))
    assert nonaffine_outputs == [5, 14, 15, 0]
    assert nonaffine_outputs[0] ^ nonaffine_outputs[1] ^ nonaffine_outputs[2] ^ nonaffine_outputs[3] == 4
    assert nonaffine_gray_outputs[0] ^ nonaffine_gray_outputs[1] ^ nonaffine_gray_outputs[2] ^ nonaffine_gray_outputs[3] == 12

    # Global affine identities at specified supplied coefficient fields.
    fields = [
        ([0, 1, 0, 1, 1], [1, 0, 0, 1, 0], [0, 0, 1, 1, 0]),
        ([1, 1, 0, 0, 1], [0, 1, 1, 0, 1], [1, 0, 1, 0, 0])]
    affinity_checks = 0
    for coefficient, left, right in fields:
        zero = [0] * len(left)
        mixed = [a ^ b for a, b in zip(left, right)]
        functions = [
            lambda field: high_scan(field, coefficient),
            lambda field: low_scan(field, coefficient),
            lambda field: gray_low_scan(field, coefficient),
            lambda field: gray_high_scan(field, coefficient)]
        for function in functions:
            assert function(mixed) == [a ^ b ^ c for a, b, c in
                                       zip(function(left), function(right), function(zero))]
            affinity_checks += 1

    # Directed words differ in length from the complete local prefix control.
    directed = []
    for digits in ([3], [0, 2, 1], [2, 0, 3, 1, 1, 0]):
        D, H = [d & 1 for d in digits], [d >> 1 for d in digits]
        U, Z = to_gray(D, H)
        Uprime, Zprime = gray_scans(U, Z)
        raw, _ = raw_B(digits)
        assert [u | ((u ^ z) << 1) for u, z in zip(Uprime, Zprime)] == raw
        assert gray_inverse(Uprime, Zprime) == (U, Z)
        directed.append({"input": list(digits), "B_output": raw,
                         "new_low": Uprime, "new_gray": Zprime})

    # Actual all-zero input ray: one local loop, not a B-power census.
    raw_zero_digit, zero_state = raw_B([0], 1)
    assert raw_zero_digit == [1] and zero_state == 1
    assert direct_scans([0, 0], [0, 0]) == ([1, 1], [0, 0])
    assert gray_scans([0, 0], [0, 0]) == ([1, 1], [1, 1])

    observer_cases = 0
    for left, right, which_digit, selected_bit in itertools.product(range(4), range(4), range(2), range(2)):
        digits = [left, right]
        U = [(d & 1) for d in digits]
        Z = [(d & 1) ^ (d >> 1) for d in digits]
        # This is the paired S observer, locally rewritten in Gray coordinates.
        pair_U = U[0] | (U[1] << 1)
        pair_Z = Z[0] | (Z[1] << 1)
        u, z = (pair_U >> which_digit) & 1, (pair_Z >> which_digit) & 1
        assert local_readout(u, z, selected_bit) == (digits[which_digit] >> selected_bit) & 1
        observer_cases += 1

    root = Path(__file__).resolve().parents[2]
    sources = [Path(__file__).resolve(),
               root / "docs/rule30/RESULTS-p3-two-affine-scans.md",
               root / "docs/rule30/RESULTS-p3-bitplane-temporal-squaring.md",
               root / "docs/rule30/RESULTS-p3-actual-b-query.md"]
    return {
        "status": "PASS", "date": "2026-09-14",
        "scope": "Conditional-affine factorization of the saved exact B equations, with a local Gray change and local observer; no improved step cost or actual B-power query algorithm",
        "complete_raw_bitplane_local_table": raw_local,
        "complete_compatible_gray_seams": compatible_gray,
        "origin_digits": origin,
        "complete_eight_input_bit_prefix_checks": prefix_checks,
        "joint_nonaffinity": {"two_digit_inputs": [0, 1, 2, 3],
                             "raw_outputs": nonaffine_outputs, "raw_rectangle_xor": 4,
                             "local_gray_outputs": nonaffine_gray_outputs, "gray_rectangle_xor": 12,
                             "scope": "arbitrary inputs; no actual seed ancestry is asserted"},
        "conditional_whole_field_affinity_controls": affinity_checks,
        "directed_word_controls": directed,
        "actual_zero_seed_loop": {"raw_B_initial_state": 1, "input_digit": 0,
                                 "output_digit": 1, "next_state": 1,
                                 "old_direct_planes": [0, 0], "new_direct_planes": [1, 0],
                                 "old_gray_planes": [0, 0], "new_gray_planes": [1, 1]},
        "complete_local_marked_observer_cases": observer_cases,
        "boundaries": {"direct_first_previous_Q": 0,
                       "direct_second_previous_P_Q": [1, 0],
                       "gray_first_previous_old_Z_new_U": [0, 1],
                       "gray_second_fictitious_previous_new_U_new_Z": [0, 0]},
        "work_scope": "Each full update is two scalar scans plus local field conversion/readout; all input/output field construction remains charged",
        "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in sources}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-two-affine-scans.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "complete_prefix_controls": result["complete_eight_input_bit_prefix_checks"],
                      "compatible_gray_seams": len(result["complete_compatible_gray_seams"]),
                      "marked_observer_cases": result["complete_local_marked_observer_cases"]}))
