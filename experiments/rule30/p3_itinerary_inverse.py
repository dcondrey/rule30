"""Independent exact inverse controls for the H itinerary conjugacy.

No imports from the primary itinerary implementation.  The all-length
inverse uses the right-permutative local equation and m(m-1) Boolean
updates.  Local K inverse rules concern finite prefixes of 2-adic maps;
they do not assert a fast K-power algorithm.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time


PERMS = {"A": (0, 3, 2, 1), "B": (1, 2, 3, 0), "C": (3, 2, 1, 0)}


def base4_digits(value, length):
    assert value >= 0 and length >= 0
    if not length:
        return []
    value &= (1 << (2 * length)) - 1
    bits = bin(value)[2:].zfill(2 * length)
    return [int(bits[end - 2:end], 2) for end in range(len(bits), 0, -2)]


def integer_from_digits(digits):
    return int("".join(str(d) for d in reversed(digits)), 4) if digits else 0


def inverse_prefix(itinerary: int, digits: int):
    """Return Phi^{-1}(itinerary) mod 4^digits and exact gate counts.

    The supplied itinerary is reduced modulo 4^digits.  At time t its
    digit supplies spatial columns zero and one.  Reconstruct successively
    z_(j+2)(t) = z_j(t+1) XOR (z_(j+1)(t) OR z_j(t)).
    """
    symbols = base4_digits(itinerary, digits)
    if not symbols:
        return 0, {"digits": 0, "boolean_updates": 0,
                   "reconstructed_column_lengths": [], "output_bits": 0}
    u, v = [a & 1 for a in symbols], [a >> 1 for a in symbols]
    initial_bits = [u[0], v[0]]
    lengths, steps = [], 0
    for _ in range(2, 2 * digits):
        size = min(len(u) - 1, len(v))
        assert size > 0
        w = [u[t + 1] ^ (v[t] | u[t]) for t in range(size)]
        steps += size
        lengths.append(size)
        initial_bits.append(w[0])
        u, v = v, w
    assert steps == digits * (digits - 1)
    result = int("".join(map(str, reversed(initial_bits))), 2)
    return result, {"digits": digits, "boolean_updates": steps,
                    "reconstructed_column_lengths": lengths,
                    "output_bits": len(initial_bits)}


def h(x):
    return (x >> 2) ^ ((x >> 1) | x)


def g(x, state):
    value = x ^ ((x << 1) | (x << 2))
    return value ^ {"A": 0, "B": 1, "C": 3 - 2 * (x & 1)}[state]


def phi_prefix(x, digits):
    """Independent forward integer evolution, used only as a control."""
    out = []
    for _ in range(digits):
        out.append(x & 3)
        x = h(x)
    return integer_from_digits(out)


def next_state(output):
    return "A" if output == 0 else "B" if output == 1 else "C"


def k_prefix(x, digits, state="C"):
    out = []
    for a in base4_digits(x, digits):
        b = PERMS[state][a]
        out.append(b)
        state = next_state(b)
    return integer_from_digits(out)


def inverse_digit(previous, current):
    if previous == 0:
        return (-current) % 4
    if previous == 1:
        return (current - 1) % 4
    return 3 - current


def k_inverse_prefix(y, digits, state="C"):
    previous = {"A": 0, "B": 1, "C": 3}[state]
    out = []
    for current in base4_digits(y, digits):
        out.append(inverse_digit(previous, current))
        previous = current
    return integer_from_digits(out)


def verify():
    started = time.monotonic()
    local_inverse = []
    for previous in range(4):
        for current in range(4):
            original = inverse_digit(previous, current)
            assert PERMS[next_state(previous)][original] == current
            p, q = previous & 1, previous >> 1
            a, b = current & 1, current >> 1
            even = a ^ (p | q)
            odd = b ^ (q | even)
            assert original == even + 2 * odd
            local_inverse.append({"previous_output_digit": previous,
                                  "current_output_digit": current,
                                  "original_digit": original})
    # H g(x) = g_next H(x), where next is selected from g(x) mod 4.
    # Above bit 1 all three g coincide with G. Their residual difference
    # below bit 2 depends on only x's low three bits, so these 24 cases
    # are the complete local proof domain.
    local_semiconjugacy = []
    for state in PERMS:
        for x in range(8):
            output = g(x, state) & 3
            following = next_state(output)
            assert output == PERMS[state][x & 3]
            assert h(g(x, state)) == g(h(x), following)
            local_semiconjugacy.append({"state": state, "low_input": x,
                                       "output_digit": output,
                                       "following_state": following})
    round_trips = []
    inputs = (0, 1, 12, 222, 891, 3204, 123456789)
    for digits in (0, 1, 2, 5, 9):
        mask = (1 << (2 * digits)) - 1
        for value in inputs:
            x = value & mask
            itinerary = phi_prefix(x, digits)
            rebuilt, stats = inverse_prefix(itinerary, digits)
            assert rebuilt == x
            # Arbitrary prescribed itinerary, rather than only Phi outputs.
            source, _ = inverse_prefix(x, digits)
            assert phi_prefix(source, digits) == x
            for state in PERMS:
                acted = k_prefix(x, digits, state)
                assert k_inverse_prefix(acted, digits, state) == x
                assert k_prefix(k_inverse_prefix(x, digits, state), digits, state) == x
                assert phi_prefix(g(source, state), digits) == acted
            round_trips.append({"digits": digits, "input": x,
                                "itinerary": itinerary,
                                "reconstructed": rebuilt, "work": stats})
    # A complete two-digit local rule is not an additive or affine map.
    # At precision 4, K(0)=15, K(1)=14, K(2)=5.  The first two values
    # force slope -1, whose predicted third value 13 is incorrect.
    affine_values = [k_prefix(x, 2) for x in range(3)]
    assert affine_values == [15, 14, 5]
    assert (2 * affine_values[1] - affine_values[0]) % 16 != affine_values[2]
    # Extend the translation-invariant *bulk* inverse rule to a bilateral
    # full shift.  These three distinct constant configurations collide.
    # This extension is not the one-sided map with its prescribed boundary.
    constant_bulk = [inverse_digit(digit, digit) for digit in range(4)]
    assert constant_bulk == [0, 0, 1, 0]
    boundary_controls = []
    for digit, expected in ((0, 3), (1, 2), (3, 0)):
        values = []
        for width in (1, 2, 5):
            input_value = integer_from_digits([digit] * width)
            actual = k_inverse_prefix(input_value, width)
            assert actual == expected
            values.append({"digits": width, "inverse_integer": actual})
        boundary_controls.append({"constant_digit": digit, "controls": values})
    return {"local_inverse_table": local_inverse,
            "local_semiconjugacy_table": local_semiconjugacy,
            "directed_round_trips": round_trips,
            "affine_mod16_counterexample": affine_values,
            "bilateral_bulk_constant_images": constant_bulk,
            "fixed_boundary_constant_ray_controls": boundary_controls,
            "elapsed_seconds": time.monotonic() - started}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    result = {"schema": "rule30.p3-itinerary-inverse.v1",
              "status": "Exact quadratic itinerary inverse and local K inverse; no fast power claim",
              "verification": verify(),
              "source_sha256": {str(here.relative_to(root)):
                                    hashlib.sha256(here.read_bytes()).hexdigest()},
              "itinerary_inverse_boolean_updates": "m*(m-1)",
              "inverse_K_local_rule_proved": True,
              "RCA54_comparison": {
                  "primary_definition": "https://arxiv.org/pdf/2103.16543",
                  "location": "Section2, equations1-2; staggered even/odd OR-controlled flips",
                  "proved": "The bilateral bulk inverse-K extension is not injective, so admits no bijective full-shift conjugacy to reversible RCA54.",
                  "scope": "The fixed-boundary one-sided inverse-K map remains bijective; constrained or nonlocal recodings are not excluded."},
              "sublinear_singleton_algorithm_proved": False}
    here.with_name("p3-itinerary-inverse.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "local_inverse_cases": 16,
                      "local_semiconjugacy_cases": 24, "directed_prefix_controls": 35,
                      "seconds": result["verification"]["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
