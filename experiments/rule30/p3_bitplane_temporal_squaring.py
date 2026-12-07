"""Exact local certificates for two temporal squarings of itinerary B.

The inverse L=B^-1 has virtual previous digit 1.  R=L^2 has a separate
origin rule and a radius-two bulk kernel.  A closed actual B^8(0) orbit
refutes replacing R^2 by its spatially decimated radius-two kernel.
There is no orbit census or claim that every structured correction fails.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import time


ROOT = Path(__file__).resolve().parents[2]
PERMS = ((0, 3, 2, 1), (1, 2, 3, 0), (3, 2, 1, 0))


def inverse_digit(previous, current):
    state = 0 if previous == 0 else 1 if previous == 1 else 2
    return PERMS[state].index(current)


def forward(row):
    state, result = 1, []
    for digit in row:
        out = PERMS[state][digit]
        result.append(out)
        state = 0 if out == 0 else 1 if out == 1 else 2
    return result


def inverse(row):
    previous, result = 1, []
    for digit in row:
        result.append(inverse_digit(previous, digit))
        previous = digit
    return result


def kernel(two_back, previous, current):
    """R=B^-2 bulk output from three consecutive input digits."""
    r, s = two_back & 1, two_back >> 1
    u, v = previous & 1, previous >> 1
    p, q = current & 1, current >> 1
    f = (s & u) ^ ((1 ^ v) & (r | s))
    t = s | (u ^ r)
    a = p ^ f
    b = q ^ (t & (a ^ v))
    return a + 2 * b


def inverse_square(row):
    if not row:
        return []
    result = [row[0] ^ 2]
    for j in range(1, len(row)):
        result.append(kernel(1 if j == 1 else row[j - 2], row[j - 1], row[j]))
    return result


def forward_square(row):
    """One spatial B^2 scan; neither intermediate B row is materialized."""
    if not row:
        return []
    result = [row[0] ^ 2]
    for j in range(1, len(row)):
        two_back, previous = (1 if j == 1 else result[j - 2]), result[j - 1]
        r, s = two_back & 1, two_back >> 1
        u, v = previous & 1, previous >> 1
        a, b = row[j] & 1, row[j] >> 1
        f = (s & u) ^ ((1 ^ v) & (r | s))
        t = s | (u ^ r)
        result.append((a ^ f) + 2 * (b ^ (t & (a ^ v))))
    return result


def fourth_bulk(window):
    assert len(window) == 5
    return kernel(*(kernel(*window[j:j + 3]) for j in range(3)))


def b0(x):
    return x ^ ((x << 1) | (x << 2)) ^ 1


def h(x):
    return (x >> 2) ^ ((x >> 1) | x)


def exact_h_orbit(x, cap=32):
    seen, states = {}, []
    while x not in seen:
        if len(states) >= cap:
            raise AssertionError("The directed orbit control hit its strict cap")
        seen[x] = len(states)
        states.append(x)
        x = h(x)
    return states, seen[x], len(states) - seen[x]


def ray_digit(digits, preperiod, period, j):
    return digits[j if j < len(digits) else preperiod + (j - preperiod) % period]


def verify():
    started = time.monotonic()
    local = []
    for r, u, p in itertools.product(range(4), repeat=3):
        independently_composed = inverse_digit(inverse_digit(r, u), inverse_digit(u, p))
        assert kernel(r, u, p) == independently_composed
        local.append([r, u, p, independently_composed])
    boundary = []
    for p in range(4):
        assert inverse(inverse([p])) == [p ^ 2]
        boundary.append([p, p ^ 2])
    virtual_origin_rejections = []
    for hypothetical in range(4):
        p = next(d for d in range(4) if kernel(hypothetical, 1, d) != (d ^ 2))
        virtual_origin_rejections.append([hypothetical, p, kernel(hypothetical, 1, p), p ^ 2])
    second_digit = []
    for u, p in itertools.product(range(4), repeat=2):
        row = [u, p]
        assert inverse_square(row) == inverse(inverse(row))
        second_digit.append([u, p, inverse_square(row)[1]])

    # The fixed radius-four truth table proves the second square in bulk.
    # It is not a family/trajectory enumeration; all 5 input digits are free.
    bulk_four = 0
    for word in itertools.product(range(4), repeat=5):
        row = list(word)
        out = row
        for _ in range(4):
            out = inverse(out)
        assert fourth_bulk(row) == out[-1]
        assert inverse_square(row) == inverse(inverse(row))
        assert forward_square(row) == forward(forward(row))
        assert inverse_square(forward_square(row)) == row
        bulk_four += 1

    x, actual_original = 0, [0]
    for _ in range(8):
        x = b0(x)
        actual_original.append(x)
    assert x == 25712
    orbit, preperiod, period = exact_h_orbit(x)
    digits = [state & 3 for state in orbit]
    assert (preperiod, period, digits) == (3, 4, [0, 0, 3, 0, 3, 3, 2])
    y = [ray_digit(digits, preperiod, period, j) for j in range(15)]
    direct = [0] * len(y)
    for _ in range(8):
        direct = forward(direct)
    assert y == direct
    recovered = inverse_square(inverse_square(y))
    b4 = [0] * len(y)
    for _ in range(4):
        b4 = forward(b4)
    assert recovered == b4 == [0, 3] * 7 + [0]
    discrepancies = []
    for j in range(7, 11):
        window = y[j - 4:j + 1]
        exact = fourth_bulk(window)
        decimated = kernel(window[0], window[2], window[4])
        assert exact != decimated
        discrepancies.append({"position": j, "window": window, "exact_L4": exact,
                              "decimated_L2": decimated, "xor_error": exact ^ decimated})
    assert [record["xor_error"] for record in discrepancies] == [1, 3, 1, 3]

    dependencies = [Path(__file__).resolve(), ROOT / "docs/rule30/RESULTS-p3-bitplane-temporal-squaring.md",
                    ROOT / "experiments/rule30/p3_actual_b_query.py",
                    ROOT / "experiments/rule30/p3_itinerary_inverse.py"]
    return {"status": "PASS", "scope": {
        "proved": ["All-input exact L^2 bitplane kernel with actual B boundary",
                   "All-input one-pass B^2 spatial scan",
                   "All-input radius-four L^4 bulk composite kernel",
                   "Actual B^8(0) has a nonzero periodic bulk correction to the stated decimation"],
        "not_proved": ["Fast arbitrary B power", "Failure of every structured nonlocal correction",
                       "Any unrestricted P3 lower bound"]},
        "local_L2_rows": local, "origin_rows": boundary, "second_digit_rows": second_digit,
        "no_second_virtual_digit_witnesses": virtual_origin_rejections,
        "radius_four_controls": bulk_four,
        "actual_witness": {"B0_iterates": actual_original, "H_states": orbit,
                           "H_preperiod": preperiod, "H_period": period, "digits": digits,
                           "ray": "003(0332)^infinity", "four_inverse_ray": "(03)^infinity",
                           "periodic_bulk_discrepancies": discrepancies},
        "sources": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in dependencies}, "elapsed_seconds": time.monotonic() - started}


if __name__ == "__main__":
    artifact = Path(__file__).with_name("p3-bitplane-temporal-squaring.json")
    result = verify()
    artifact.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "artifact": str(artifact),
                      "seconds": result["elapsed_seconds"]}))
