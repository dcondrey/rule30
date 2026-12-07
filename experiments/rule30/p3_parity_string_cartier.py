"""Exact two-column Cartier composition and actual-orbit central holonomy.

All operations are on bits. The paired evaluator takes a supplied fine
driver history; its linear input cost is recorded, not hidden in a jump.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


BITS = tuple(itertools.product(range(2), repeat=3))
CONTROLS = tuple(itertools.product(range(2), repeat=2))


def physical(state):
    u, v, w = state
    return u + 2 * (w ^ u ^ (u & v))


def drivers(state):
    u, v, w = state
    return u | w, 1 ^ w ^ u ^ (u & v)


def physical_drivers(digit):
    return int(digit != 0), 1 ^ (digit >> 1)


def step(state, c, d):
    u, v, w = state
    return u ^ c, v ^ d, w ^ (c & v)


def controlled_digit(previous, current):
    """Independent arithmetic forward A/B/C permutations."""
    return ((-current) if previous == 0 else current + 1 if previous == 1
            else 3 - current) % 4


def b_row(row):
    previous = 1
    out = []
    for current in row:
        previous = controlled_digit(previous, current)
        out.append(previous)
    return out


def derivative(pre, c, d):
    u, v, w = pre
    return c & (1 ^ w ^ (u & v)), c ^ (d & (u ^ c))


def coefficients_post(post, c, d):
    """No odd-state argument: current first carry and current fine input."""
    u, v, w = post
    g = c & (1 ^ w ^ (u & v) ^ (u & d))
    f = c ^ (d & u)
    e = (u & (w ^ v)) ^ (c & (u | w)) ^ (d & u)
    return g, f, e


def coefficients_physical(upstream, current):
    """No orientation argument: two adjacent UPDATED physical digits."""
    p, q = upstream & 1, upstream >> 1
    a, b = current & 1, current >> 1
    c = p | q
    return (c & (1 ^ b ^ (a & q)),
            c ^ (a & (1 ^ q)),
            (a & b) ^ (c & (a | b)) ^ (a & q))


def macro(state, coefficients):
    p, v, q = state
    g, f, e = coefficients
    return p ^ g, v ^ f, q ^ (g & v) ^ e


def physical_macro(digit, coefficients):
    a, b = digit & 1, digit >> 1
    g, f, e = coefficients
    a ^= g
    return a + 2 * (b ^ e ^ g ^ (f & a))


def paired_history(controls):
    """Construct both columns on supplied fine history, sharing first carry.

    Returns final carries and records each even macro coefficient. Only a
    streaming constant-space state is needed unless records are requested.
    This implementation returns the records for exact verification.
    """
    first = second = (0, 0, 0)
    records = []
    for t, (c, d) in enumerate(controls, 1):
        first = step(first, c, d)
        if t % 2 == 0:
            coeff = coefficients_post(first, c, d)
            second = macro(second, coeff)
            records.append({"time": t, "first": first,
                            "coefficients": coeff, "second": second})
    if len(controls) % 2:
        second = step(second, *drivers(first))
    return {"first": first, "second": second, "even_records": records,
            "costs": {"fine_input_positions": len(controls),
                      "first_carry_updates": len(controls),
                      "second_macro_updates": len(controls) // 2,
                      "second_trailer_updates": len(controls) % 2}}


def direct_history(controls):
    first = second = (0, 0, 0)
    trace = []
    for c, d in controls:
        first = step(first, c, d)
        second = step(second, *drivers(first))
        trace.append((first, second))
    return first, second, trace


def integral(values):
    result = []
    running = 0
    for value in values:
        running ^= value
        result.append(running)
    return result


def verify():
    local_physical = derivative_checks = post_checks = physical_coeff_checks = 0
    for upstream, current in itertools.product(BITS, repeat=2):
        c, d = drivers(upstream)
        assert (c, d) == physical_drivers(physical(upstream))
        assert physical(step(current, c, d)) == controlled_digit(
            physical(upstream), physical(current))
        local_physical += 1
    for pre, (c, d) in itertools.product(BITS, CONTROLS):
        post = step(pre, c, d)
        g, f = derivative(pre, c, d)
        assert g == (drivers(pre)[0] ^ drivers(post)[0])
        assert f == (drivers(pre)[1] ^ drivers(post)[1])
        derivative_checks += 1
        e = drivers(post)[0] & drivers(pre)[1]
        assert coefficients_post(post, c, d) == (g, f, e)
        post_checks += 1
    for upstream, post in itertools.product(BITS, repeat=2):
        assert coefficients_post(post, *drivers(upstream)) == coefficients_physical(
            physical(upstream), physical(post))
        physical_coeff_checks += 1
    existing_square_checks = 0
    for upstream, current in itertools.product(range(4), repeat=2):
        p, q = upstream & 1, upstream >> 1
        a, b = current & 1, current >> 1
        g, f, e = coefficients_physical(upstream, current)
        # Existing bitplane-temporal-squaring kernel, not a new bulk map.
        F = (q & a) ^ ((1 ^ b) & (p | q))
        T = q | (a ^ p)
        assert (g, f) == (F, T)
        assert e == ((g & (1 ^ f)) ^ (f & b))
        existing_square_checks += 1

    pair_checks = 0
    for first, second, odd, even in itertools.product(BITS, BITS, CONTROLS, CONTROLS):
        xodd = step(first, *odd)
        xeven = step(xodd, *even)
        direct = step(step(second, *drivers(xodd)), *drivers(xeven))
        coeff = coefficients_post(xeven, *even)
        assert macro(second, coeff) == direct
        pair_checks += 1
    physical_macro_checks = 0
    for state, coeff in itertools.product(BITS, BITS):
        assert physical(macro(state, coeff)) == physical_macro(physical(state), coeff)
        physical_macro_checks += 1

    shuffle_checks = 0
    for F, G, f, g in itertools.product(range(2), repeat=4):
        assert ((F ^ f) & (G ^ g)) ^ (F & G) == ((f & G) ^ (g & F) ^ (f & g))
        shuffle_checks += 1
    cartier_checks = 0
    for support in range(8):
        values = [int(j == support) for j in range(8)]
        square = integral(integral(values))
        for t in range(1, 9):
            assert square[t - 1] == (sum(values[j - 1] for j in range(1, t + 1)
                                        if j % 2 == t % 2) % 2)
            cartier_checks += 1

    # Saved finite zero orbit, not a regenerated longer center census.
    here = Path(__file__).resolve()
    rows = json.loads(here.with_name("p3-autonomous-profile-bound.json").read_text())[
        "verification"]["known_three_digit_zero_orbit"]
    assert len(rows) == 32 and rows[0] == [0, 0, 0]
    assert all(b_row(rows[t]) == rows[(t + 1) % 32] for t in range(32))
    signature_nonclosure = [{"time": t, "pair": rows[t][:2],
                            "signature": coefficients_physical(*rows[t][:2])}
                           for t in (2, 4, 6)]
    assert [record["pair"] for record in signature_nonclosure] == [[2, 2], [0, 3], [2, 3]]
    assert [record["signature"] for record in signature_nonclosure] == [
        (0, 1, 1), (0, 1, 1), (1, 1, 1)]
    root_controls = [physical_drivers(rows[t % 32][0]) for t in range(1, 9)]
    root_trace = direct_history(root_controls)
    root_pairs = paired_history(root_controls)
    assert root_trace[:2] == (root_pairs["first"], root_pairs["second"])
    assert root_pairs["first"] == (0, 0, 0)
    assert [record["coefficients"] for record in root_pairs["even_records"]] == [
        (0, 1, 1), (0, 1, 1), (1, 1, 1), (0, 0, 0)]
    assert [physical(first) for first, _ in root_trace[2]] == [rows[t][1] for t in range(1, 9)]

    controls = [physical_drivers(rows[t % 32][1]) for t in range(1, 33)]
    first, second, trace = direct_history(controls)
    paired = paired_history(controls)
    assert (first, second) == (paired["first"], paired["second"])
    assert first == (0, 0, 0) and second == (0, 0, 1)
    assert all(physical(trace[t - 1][0]) == rows[t % 32][2] for t in range(1, 33))
    energies = [record["coefficients"][2] for record in paired["even_records"]]
    assert energies == [1, 0, 1, 1, 1, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0]
    assert sum(energies) % 2 == 1
    cross = sum(record["coefficients"][0] & (0 if i == 0 else paired[
        "even_records"][i - 1]["second"][1]) for i, record in enumerate(paired[
            "even_records"])) % 2
    assert cross == 0
    fourth = json.loads(here.with_name("p3-b-two-channel-block.json").read_text())[
        "verification"]["actual_same_phase_causal_Q_slaving_failure"]
    assert fourth["original_B_exponent"] == 32
    assert fourth["original_B_zero_mod256"] == 128
    assert fourth["itinerary_B_zero_first4_digits"] == [0, 0, 0, 2]
    assert physical(second) == fourth["itinerary_B_zero_first4_digits"][3]

    # Only supplied-history controls; no actual-ancestry assertion for these.
    cochain_words = [[(0, 1), (1, 0), (1, 0), (0, 1), (0, 1), (0, 1)],
                     [(0, 1), (0, 1), (1, 0), (1, 0), (0, 1), (0, 1)]]
    cochain = [paired_history(word) for word in cochain_words]
    assert cochain[0]["first"] == cochain[1]["first"]
    assert cochain[0]["second"][:2] == cochain[1]["second"][:2]
    assert (sum(r["coefficients"][2] for r in cochain[0]["even_records"]) % 2) != (
        sum(r["coefficients"][2] for r in cochain[1]["even_records"]) % 2)
    history_checks = []
    for length in (0, 1, 2, 3, 7, 8, 31, 32):
        prefix = controls[:length]
        direct = direct_history(prefix)
        result = paired_history(prefix)
        assert direct[:2] == (result["first"], result["second"])
        history_checks.append({"length": length, "costs": result["costs"]})
    return {"local_physical_rows": local_physical,
            "local_derivative_rows": derivative_checks,
            "post_state_rows": post_checks,
            "physical_coefficient_rows": physical_coeff_checks,
            "existing_B_square_kernel_rows": existing_square_checks,
            "all_two_step_carry_rows": pair_checks,
            "physical_macro_rows": physical_macro_checks,
            "shuffle_increment_rows": shuffle_checks,
            "cartier_basis_checks": cartier_checks,
            "physical_macro_table": [
                {"upstream_even_digit": a, "current_even_digit": b,
                 "g_f_E": coefficients_physical(a, b)}
                for a, b in itertools.product(range(4), repeat=2)],
            "actual_period8_macro_identity": {"fine_controls": root_controls,
                "first_carry_trace": [first for first, _ in root_trace[2]],
                "paired": root_pairs, "closed_root_phase_mod4": 0},
            "actual_unphased_signature_nonclosure": signature_nonclosure,
            "actual_period32_central_holonomy": {
                "driver_column": 1, "fine_times": [1, 32],
                "driver_digits": [rows[t % 32][1] for t in range(1, 33)],
                "paired": paired, "E_even": energies, "E_sum": 1,
                "ordered_g_V_cross_sum": cross,
                "initial_retained_state": [0, 0, 0, 0, 0, 0],
                "final_retained_state": [0, *first, *second[:2]],
                "retained_state_order": ["time_mod32", "U", "V", "W", "P2", "V2"],
                "physical_fourth_digit": physical(second),
                "independent_saved_fourth_digit_certificate": fourth,
                "absolute_time_coboundaries_excluded": False},
            "supplied_history_cochain_collision": {"controls": cochain_words,
                "results": cochain, "actual_ancestry_asserted": False},
            "paired_history_controls": history_checks}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    dependencies = (here, root / "docs/rule30/RESULTS-p3-parity-string-cartier.md",
                    here.with_name("p3-autonomous-profile-bound.json"),
                    here.with_name("p3-b-two-channel-block.json"))
    result = {"schema": "rule30.p3-parity-string-cartier.v1", "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in dependencies},
              "scope": "Exact two-spatial-column Cartier composition and local physical macro coefficients. Actual closed retained-state cycle has central holonomy1. Fine-history construction remains linear; no all-scale sublinear query recurrence proved."}
    here.with_name("p3-parity-string-cartier.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "local_physical_rows": 64,
                      "two_step_carry_rows": result["verification"]["all_two_step_carry_rows"],
                      "actual_central_holonomy": result["verification"][
                          "actual_period32_central_holonomy"]["E_sum"]}))


if __name__ == "__main__":
    main()
