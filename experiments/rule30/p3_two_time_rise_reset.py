"""Exact two-time B/C high-field reduction to intermediate low-field rises.

Three affine scans, with local field construction still charged.  This is
not an improved one-step B^2 complexity bound or a temporal query shortcut.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def raw_B(digits, state=1):
    """Independent arithmetic form of the three output-driven permutations."""
    result = []
    for digit in digits:
        if digit not in range(4) or state not in range(3):
            raise ValueError("invalid digit or state")
        out = (-digit if state == 0 else digit + 1 if state == 1 else 3 - digit) % 4
        result.append(out)
        state = 0 if out == 0 else 1 if out == 1 else 2
    return result, state


def binary_fields(left, right):
    if len(left) != len(right) or any(x not in (0, 1) for x in (*left, *right)):
        raise ValueError("equal-length binary fields required")


def rise_mask(A):
    """ZERO extension is used here, irrespective of the physical B boundary."""
    if any(a not in (0, 1) for a in A):
        raise ValueError("binary field required")
    previous, result = 0, []
    for a in A:
        result.append(a & (1 ^ previous))
        previous = a
    return result


def high_from_rises(Z, rho):
    binary_fields(Z, rho)
    if any(a & b for a, b in zip(rho, rho[1:])):
        raise ValueError("rise mask must have no adjacent ones")
    previous_q, previous_z, result = 0, 0, []
    for z, r in zip(Z, rho):
        q = z ^ ((1 ^ r) & previous_q) ^ (r & (1 ^ previous_z))
        result.append(q)
        previous_q, previous_z = q, z
    return result


def last_rise_bit(Z, rho, index):
    """Validate supplied fields, then read the requested prefix literally."""
    binary_fields(Z, rho)
    if not 0 <= index < len(Z) or any(a & b for a, b in zip(rho, rho[1:])):
        raise ValueError("invalid index or rise mask")
    last = next((j for j in range(index, -1, -1) if rho[j]), None)
    value = int(last is not None)
    for j in range(0 if last is None else max(0, last - 1), index + 1):
        value ^= Z[j]
    return value


def high_C_from_rises(Z, rho, H0):
    binary_fields(Z, rho)
    if H0 not in (0, 1) or any(a & b for a, b in zip(rho, rho[1:])):
        raise ValueError("invalid C boundary or rise mask")
    if not Z:
        return []
    result = [H0]
    for i in range(1, len(Z)):
        if i == 1:
            q = Z[i] ^ result[-1]
        else:
            q = Z[i] ^ ((1 ^ rho[i]) & result[-1]) ^ (rho[i] & (1 ^ Z[i - 1]))
        result.append(q)
    return result


def last_C_rise_bit(Z, rho, H0, index):
    """C's reset search excludes sites0/1, with a separately supplied H0."""
    binary_fields(Z, rho)
    if (H0 not in (0, 1) or not 0 <= index < len(Z)
            or any(a & b for a, b in zip(rho, rho[1:]))):
        raise ValueError("invalid C boundary, index, or rise mask")
    last = next((j for j in range(index, 1, -1) if rho[j]), None)
    value = H0 if last is None else 1
    for j in range(1 if last is None else last - 1, index + 1):
        value ^= Z[j]
    return value


def two_time(D, H, generator="B"):
    binary_fields(D, H)
    if generator not in ("B", "C"):
        raise ValueError("generator must be B or C")
    Z = [d ^ h for d, h in zip(D, H)]
    previous_A, previous_Z = (1, 0) if generator == "B" else (0, 1)
    A = []
    for d, z in zip(D, Z):
        a = d ^ previous_Z ^ ((1 ^ previous_Z) & previous_A)
        A.append(a)
        previous_A, previous_Z = a, z
    rho = rise_mask(A)
    q = high_from_rises(Z, rho) if generator == "B" else high_C_from_rises(Z, rho, H[0] if H else 0)
    previous_p, previous_q = (1, 0) if generator == "B" else (0, 1)
    p = []
    for a, high in zip(A, q):
        low = a ^ previous_q ^ ((1 ^ previous_q) & previous_p)
        p.append(low)
        previous_p, previous_q = low, high
    return {"intermediate_low": A, "rise_mask": rho, "old_gray": Z,
            "new_low": p, "new_high": q,
            "new_gray": [low ^ high for low, high in zip(p, q)],
            "affine_scan_sites": 3 * len(D)}


def packed(low, high):
    return [a | (b << 1) for a, b in zip(low, high)]


def verify():
    # Complete local truth table: independent raw B, both inverse relations,
    # and the intermediate Gray identity Z=L_A Hnew.
    local = []
    for previous_low, previous_high, d, h in itertools.product((0, 1), repeat=4):
        preceding = previous_low | (previous_high << 1)
        state = 0 if preceding == 0 else 1 if preceding == 1 else 2
        out, _ = raw_B([d | (h << 1)], state)
        a, r = out[0] & 1, out[0] >> 1
        assert h == r ^ d ^ ((1 ^ d) & previous_high)
        assert d ^ h == r ^ (a & previous_high)
        assert a == d ^ previous_high ^ ((1 ^ previous_high) & previous_low)
        local.append([previous_low, previous_high, d, h, a, r])

    product_cases = 0
    for a_previous, a, q2, q1, q in itertools.product((0, 1), repeat=5):
        previous_r = q1 ^ ((1 ^ a_previous) & q2) ^ a_previous
        r = q ^ ((1 ^ a) & q1) ^ a
        rho = a & (1 ^ a_previous)
        assert r ^ (a & previous_r) == q ^ q1 ^ (rho & (1 ^ q2))
        product_cases += 1

    reset_cases = 0
    for a2, a1, a, q3, q2, q1, q in itertools.product((0, 1), repeat=7):
        previous_rho, rho = a1 & (1 ^ a2), a & (1 ^ a1)
        assert not (rho & previous_rho)
        previous_z = q1 ^ q2 ^ (previous_rho & (1 ^ q3))
        z = q ^ q1 ^ (rho & (1 ^ q2))
        assert q == z ^ ((1 ^ rho) & q1) ^ (rho & (1 ^ previous_z))
        reset_cases += 1

    c_origin_product_cases = 0
    for a0, a1, a2, q0, q1, q2 in itertools.product((0, 1), repeat=6):
        A, q = [a0, a1, a2], [q0, q1, q2]
        rho = rise_mask(A)
        # Physical C inverse high equation has previous q=1 at the origin.
        middle, previous_q = [], 1
        for a, high in zip(A, q):
            middle.append(high ^ a ^ ((1 ^ a) & previous_q))
            previous_q = high
        Z = [middle[0] ^ a0, middle[1] ^ (a1 & middle[0]),
             middle[2] ^ (a2 & middle[1])]
        for i in range(3):
            expected = q[i] ^ (q[i - 1] if i else 0)
            expected ^= rho[i] & (1 ^ (q[i - 2] if i >= 2 else 0))
            expected ^= int(i == 0) ^ (rho[1] if i == 1 else 0)
            assert Z[i] == expected
        assert high_C_from_rises(Z, rho, q0) == q
        c_origin_product_cases += 1

    origin = []
    for generator, state in (("B", 1), ("C", 2)):
        for digit in range(4):
            answer = two_time([digit & 1], [digit >> 1], generator)
            once, _ = raw_B([digit], state)
            twice, _ = raw_B(once, state)
            assert packed(answer["new_low"], answer["new_high"]) == twice
            assert answer["rise_mask"] == answer["intermediate_low"]
            origin.append({"generator": generator, "input": digit, "intermediate_digit": once[0],
                           "two_time_digit": twice[0], "rho0": answer["rise_mask"][0]})

    prefix_cases = 0
    c_second_site_cases = 0
    for generator, state in (("B", 1), ("C", 2)):
        for digits in itertools.product(range(4), repeat=3):
            answer = two_time([d & 1 for d in digits], [d >> 1 for d in digits], generator)
            once, _ = raw_B(digits, state)
            twice, _ = raw_B(once, state)
            assert answer["intermediate_low"] == [d & 1 for d in once]
            assert packed(answer["new_low"], answer["new_high"]) == twice
            assert answer["affine_scan_sites"] == 9
            previous_p, previous_q = (1, 0) if generator == "B" else (0, 1)
            recovered_A = []
            for p, q in zip(answer["new_low"], answer["new_high"]):
                recovered_A.append(p ^ (previous_p | previous_q))
                previous_p, previous_q = p, q
            assert recovered_A == answer["intermediate_low"]
            if generator == "C":
                assert answer["new_high"][0] == digits[0] >> 1
                assert answer["new_high"][1] == answer["old_gray"][1] ^ (digits[0] >> 1)
                c_second_site_cases += 1
            prefix_cases += 1

    # Complete six-bit supplied (Z,A) controls, independent second-order solve.
    last_rise_cases, c_last_rise_cases = 0, 0
    for fields in itertools.product((0, 1), repeat=6):
        Z, A = fields[:3], fields[3:]
        rho = rise_mask(A)
        q = high_from_rises(Z, rho)
        q2, q1 = 0, 0
        for i, (z, r) in enumerate(zip(Z, rho)):
            direct = z ^ q1 ^ (r & (1 ^ q2))
            assert direct == q[i] == last_rise_bit(Z, rho, i)
            q2, q1 = q1, direct
            last_rise_cases += 1
        for H0 in (0, 1):
            cq = high_C_from_rises(Z, rho, H0)
            assert cq == [last_C_rise_bit(Z, rho, H0, i) for i in range(3)]
            c_last_rise_cases += 3

    directed = []
    for generator, state in (("B", 1), ("C", 2)):
        for digits in ([], [3], [0, 3, 1, 2], [2, 1, 0, 3, 3, 1, 0]):
            answer = two_time([d & 1 for d in digits], [d >> 1 for d in digits], generator)
            once, _ = raw_B(digits, state)
            twice, _ = raw_B(once, state)
            assert packed(answer["new_low"], answer["new_high"]) == twice
            directed.append({"generator": generator, "input": list(digits), "two_time_output": twice})

    center_indices = []
    for h, e in itertools.product((1, 2, 3, 9), (0, 1)):
        n, N, j = 2 * h + e, h + 1 + e, h - 1
        old_time = N - 2
        assert old_time == (h - 1 if e == 0 else h)
        assert j >= 0 and old_time >= 0 and old_time + 2 == N
        center_indices.append({"center_time": n, "generator": "C" if e == 0 else "B",
                               "high_digit_index": j, "target_power": N,
                               "old_power": old_time, "intermediate_low_power": N - 1,
                               "C_old_H0": old_time % 2 if e == 0 else None})
    # C toggles the high root bit, independently of the other input bit.
    for digit in range(4):
        out, _ = raw_B([digit], 2)
        assert (out[0] >> 1) == 1 ^ (digit >> 1)

    # All-length zero-Gray proof templates: q0=1 when A0=1, and q=1 is
    # preserved for BOTH possible rho values.  Then p=1+A at every site.
    assert high_from_rises([0], [1]) == [1]
    zero_gray_local = []
    for rho, a in itertools.product((0, 1), repeat=2):
        q = ((1 ^ rho) & 1) ^ rho
        assert q == 1
        p = a ^ 1
        assert p ^ q == a
        zero_gray_local.append([rho, a, q, p, p ^ q])

    root = Path(__file__).resolve().parents[2]
    archive_path = root / "experiments/rule30/p3-b-two-channel-block.json"
    archive = json.loads(archive_path.read_text())
    checked_archive_hashes = {}
    for filename, expected in archive["source_sha256"].items():
        path = archive_path.parent / filename
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        assert actual == expected, filename
        checked_archive_hashes[filename] = actual
    saved = {row["B_exponent"]: row for row in
             archive["verification"]["actual_seed_ray_certificates"]
             if row["B_exponent"] in (4, 6)}
    assert saved[4]["output_prefix"] == [0] and saved[4]["output_period"] == [3, 0]
    assert saved[6]["output_prefix"] == [2] and saved[6]["output_period"] == [3, 3, 2, 2]
    for row in saved.values():
        assert row["rows"][0]["carrier"] == [1] * row["B_exponent"]
        assert all(left["next_carrier"] == right["carrier"]
                   for left, right in zip(row["rows"], row["rows"][1:]))
        assert row["rows"][-1]["next_carrier"] == row["rows"][row["transient"]]["carrier"]
    # We read the frozen cascade certificate and its hashes; we DO NOT rebuild
    # either B^4/B^6 zero orbit.  Only the new Gray-low scan is replayed below.
    d_period = [0, 1, 0, 1]
    carry, A_period = 1, []
    for d in d_period:
        carry ^= d
        A_period.append(carry)
    assert carry == 1 and A_period == [1, 0, 0, 1]
    q_period, p_period = [1] * 4, [1 ^ a for a in A_period]
    assert packed(p_period, q_period) == [2, 3, 3, 2]
    seed = two_time([0], [0])
    assert packed(seed["new_low"], seed["new_high"]) == [2]
    assert seed["intermediate_low"] == [1]
    seed_first, seed_state = raw_B([0])
    assert seed_first == [1] and seed_state == 1

    sources = [Path(__file__).resolve(),
               root / "docs/rule30/RESULTS-p3-two-time-rise-reset.md",
               root / "docs/rule30/RESULTS-p3-two-affine-scans.md",
               root / "docs/rule30/RESULTS-p3-b-two-channel-block.md",
               root / "docs/rule30/RESULTS-p3-actual-b-query.md", archive_path]
    return {"status": "PASS", "date": "2026-09-14",
            "scope": "Exact two-time B/C rise-reset high field with both center parities expressed as high queries; the intermediate low field remains charged. Three affine scans for full output, no improved step work or P3 query bound",
            "complete_raw_B_local_relations": local,
            "complete_operator_product_cases": product_cases,
            "complete_hard_core_reset_cases": reset_cases,
            "complete_C_boundary_operator_cases": c_origin_product_cases,
            "C_origin_and_second_site_prefix_cases": c_second_site_cases,
            "origin_controls": origin, "complete_three_digit_prefixes": prefix_cases,
            "last_rise_readout_cases": last_rise_cases,
            "C_last_rise_readout_cases": c_last_rise_cases,
            "marked_center_index_algebra": center_indices,
            "directed_words": directed, "zero_gray_induction_local_cases": zero_gray_local,
            "actual_zero_time_control": {"old_ray": "0^infinity", "A_ray": "1^infinity",
                                          "q_ray": "1^infinity", "p_ray": "0^infinity",
                                          "output_ray": "2^infinity"},
            "saved_actual_time_four_control": {"old_ray": "(03)^infinity", "old_gray": "0^infinity",
                                                "A_period": A_period, "gray_scan_initial_and_final_carry": 1,
                                                "q_period": q_period, "p_period": p_period,
                                                "output_period": [2, 3, 3, 2],
                                                "saved_exponents_read": [4, 6],
                                                "zero_orbit_cascades_rebuilt": 0},
            "verified_saved_source_hashes": checked_archive_hashes,
            "boundaries": {"B_construct_A_previous_A_Z": [1, 0], "C_construct_A_previous_A_Z": [0, 1],
                           "rise_previous_A": 0, "B_high_previous_q_Z": [0, 0],
                           "C_high_initial_two_values": ["H0", "Z1 XOR H0"],
                           "B_final_low_previous_p_q": [1, 0], "C_final_low_previous_p_q": [0, 1]},
            "cost": "Three length-m affine scans and O(m) local field work for full output; high-only marked queries may omit the final low scan. Both last-rise APIs validate all supplied fields, then read the requested prefix literally. Constructing A, reset locations, and Gray range parities is not free.",
            "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in sources}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-two-time-rise-reset.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "reset_cases": result["complete_hard_core_reset_cases"],
                      "raw_prefixes": result["complete_three_digit_prefixes"],
                      "last_rise_readouts": result["last_rise_readout_cases"]}))
