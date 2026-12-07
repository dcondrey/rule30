"""Exact ordered boundary-defect factorization, with finite-support controls.

This implements a bulk identity, not a fast Rule30 query. A single conjugated
root flip on zero already contains the complete singleton row. Small finite
permutations certify noncommutation and an order16 product, without a group
closure search or a prefix census.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time


def A(x):
    return x ^ ((x << 1) | (x << 2))


def inverse_A(y, precision):
    previous = previous2 = result = 0
    for j in range(precision):
        bit = ((y >> j) & 1) ^ (previous | previous2)
        result |= bit << j
        previous2, previous = previous, bit
    return result


def boundary(kind, x):
    if kind == "I":
        return x
    if kind == "tau":
        return x ^ 1
    assert kind == "sigma"
    return (x & ~3) | ((x-1) & 3)


def conjugate(kind, j, x):
    """A^j o boundary(kind) o A^(-j), using its proved finite support."""
    assert j >= 0
    if kind == "I":
        return x
    precision = 2*j+(1 if kind == "tau" else 2)
    mask = (1 << precision)-1
    value = x & mask
    for _ in range(j):
        value = inverse_A(value, precision)
    value = boundary(kind, value)
    for _ in range(j):
        value = A(value) & mask
    return (x & ~mask) | value


def factored_word(word, x):
    result = x
    for _ in word:
        result = A(result)
    for i, letter in enumerate(word):
        result = conjugate({"A": "I", "B": "tau", "C": "sigma"}[letter],
                           len(word)-1-i, result)
    return result


def raw_word(word, x):
    """Independent finite raw-memory transducer for the original word."""
    precision = x.bit_length()+2*len(word)+2
    for letter in word:
        previous, previous2 = {"A": (0, 0), "B": (0, 1), "C": (1, 0)}[letter]
        result = 0
        for j in range(precision):
            bit = (x >> j) & 1
            result |= (bit ^ (previous | previous2)) << j
            previous2, previous = previous, bit
        x = result
    return x


def audit():
    start = time.monotonic()
    inverse_controls = 0
    for h in range(1, 10):
        mask = (1 << h)-1
        for x in range(1 << h):
            assert inverse_A(A(x) & mask, h) == x
            assert A(inverse_A(x, h)) & mask == x
            inverse_controls += 2
    words = ("", "A", "B", "C", "AB", "BC", "CBA", "ABCC", "CACABBC")
    factor_controls = 0
    for word in words:
        for x in (0, 1, 2, 3, 17, 255, (1 << 100)+5):
            assert factored_word(word, x) == raw_word(word, x)
            factor_controls += 1
    sharp = []
    for j in range(9):
        tau_value, sigma_value = 1, 3
        for _ in range(j):
            tau_value, sigma_value = A(tau_value), A(sigma_value)
        assert conjugate("tau", j, 0) == tau_value
        assert conjugate("sigma", j, 0) == sigma_value
        assert tau_value.bit_length() == 2*j+1
        assert sigma_value.bit_length() == 2*j+2
        for kind, width in (("tau", 1), ("sigma", 2)):
            x = (1 << (2*j+width+17))+23
            result = conjugate(kind, j, x)
            assert (result ^ x) >> (2*j+width) == 0
        sharp.append({"j": j, "tau_at_zero": tau_value,
                      "tau_highest_one": 2*j,
                      "sigma_at_zero": sigma_value,
                      "sigma_highest_one": 2*j+1,
                      "singleton_center_bit": (tau_value >> j) & 1})
    first = boundary("tau", conjugate("tau", 2, 0))
    second = conjugate("tau", 2, boundary("tau", 0))
    assert (first, second) == (24, 8)
    # Both factors fix all bits >=7, so this is the exact full-map order.
    product = tuple(boundary("tau", conjugate("tau", 3, x)) for x in range(128))
    seen = set()
    lengths = []
    zero_cycle = []
    for x in range(128):
        if x in seen:
            continue
        cycle = []
        y = x
        while y not in seen:
            seen.add(y)
            cycle.append(y)
            y = product[y]
        assert y == x
        lengths.append(len(cycle))
        if x == 0:
            zero_cycle = cycle
    assert max(lengths) == 16
    assert all(16 % length == 0 for length in lengths)
    assert zero_cycle == [0, 110, 108, 106, 96, 78, 76, 74, 64, 46, 44, 42, 32, 14, 12, 10]
    return {"schema": "rule30.p3-conjugated-defects.v1",
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "inverse_controls": inverse_controls,
            "ordered_factorization_controls": factor_controls,
            "sharp_support_and_singleton_embedding_controls": sharp,
            "noncommutation": {"input": 0, "tau_after_gamma2": first,
                               "gamma2_after_tau": second,
                               "exact_support_bits": 5},
            "fixed_D8_closure_falsifier": {"map": "tau o Ad_A^3(tau)",
                                           "exact_support_bits": 7,
                                           "full_map_order": 16,
                                           "zero_cycle": zero_cycle,
                                           "cycle_lengths": lengths},
            "scope": "Exact ordered factorization and finite-support permutations. One conjugated root flip on zero equals the singleton row, so conjugation evaluation is a paid unresolved query operation, not a free finite-group label.",
            "sublinear_algorithm_proved": False,
            "seconds": time.monotonic()-start}


if __name__ == "__main__":
    result = audit()
    Path(__file__).with_name("p3-conjugated-defects.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"verified": True, "factorization_controls": result["ordered_factorization_controls"],
                      "seconds": result["seconds"]}))
