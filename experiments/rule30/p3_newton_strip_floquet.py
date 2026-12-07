"""Exact periodic-strip evaluation of the actual initialized Newton iterates.

This is a polynomial-in-width query for each fixed round count, not a
sublinear Rule30 center algorithm. All reference periods are constructed.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def q_width(j):
    if j < 0:
        raise ValueError("negative spatial index")
    return 1 << j.bit_length()


def period_bound(k, j):
    if k < 1 or j < 0:
        raise ValueError("positive round and nonnegative index required")
    return 1 << sum(h.bit_length() for h in range(max(1, j-k+1), j+1))


def additive(v):
    return v ^ (v << 1) ^ (v << 2)


def newton_step(a, v):
    return (additive(v) ^ ((a & (v << 1)) << 1)
            ^ ((v & (a << 1)) << 1) ^ ((a & (a << 1)) << 1))


def identity(d):
    return [1 << i for i in range(d)]


def apply(matrix, vector):
    return sum(((row & vector).bit_count() & 1) << i
               for i, row in enumerate(matrix))


def compose(after, before):
    """Matrix for after(before(v)); rows are F2 bit masks."""
    result = []
    for row in after:
        value = 0
        while row:
            low = row & -row
            value ^= before[low.bit_length()-1]
            row ^= low
        result.append(value)
    return result


def local_matrix(a, j):
    """Fold the affine source into column0, valid on the invariant v0=1."""
    if not a & 1:
        raise ValueError("actual positive-round references have a0=1")
    result = identity(j+1)
    for i in range(1, j+1):
        a1 = (a >> (i-1)) & 1
        a2 = (a >> (i-2)) & 1 if i >= 2 else 0
        result[i] ^= (1 ^ a2) << (i-1)
        if i >= 2:
            result[i] ^= (1 ^ a1) << (i-2)
        result[i] ^= a1 & a2
    return result


def lower_layers_step(layers, mask):
    """All layers use the OLD preceding layer, not its newly updated row."""
    return ([additive(layers[0]) & mask]
            + [newton_step(layers[i-1], layers[i]) & mask
               for i in range(1, len(layers))])


def strip_query(k, t, j):
    """Return the kth actual Newton row modulo X^(j+1), with paid construction.

    No cap or supplied later trajectory is used. For fixed k the operation
    count is polynomial in j and in the binary length of t. This does NOT
    make a center query sublinear when j=t or k grows with t.
    """
    if k < 1 or t < 0 or j < 0:
        raise ValueError("invalid query")
    mask = (1 << (j+1))-1
    if j == 0:
        return 1
    if k == 1:
        n = t % q_width(j)
        result, shift = 1, 1
        while n:
            if n & 1:
                result = (result ^ (result << shift)
                          ^ (result << (2*shift))) & mask
            n >>= 1
            shift *= 2
        return result

    p = period_bound(k-1, j-1)
    quotient, remainder = divmod(t, p)
    quotient %= q_width(j)
    layers = [1] * (k-1)
    reference_mask = (1 << j)-1
    monodromy = identity(j+1)
    phase = identity(j+1) if remainder == 0 else None
    for step in range(p):
        monodromy = compose(local_matrix(layers[-1], j), monodromy)
        if step+1 == remainder:
            phase = monodromy.copy()
        layers = lower_layers_step(layers, reference_mask)
    assert phase is not None
    value = 1
    power = monodromy
    while quotient:
        if quotient & 1:
            value = apply(power, value)
        quotient >>= 1
        if quotient:
            power = compose(power, power)
    return apply(phase, value)


def scalar_rule(a):
    return (30 >> (4*a[0]+2*a[1]+a[2])) & 1


def scalar_newton(a, v):
    result = scalar_rule(a)
    for i in range(3):
        changed = list(a)
        changed[i] ^= 1
        result ^= (scalar_rule(a) ^ scalar_rule(changed)) & (a[i] ^ v[i])
    return result


def scalar_row(a, v):
    d = len(v)
    return [scalar_newton([a[i-h] if i >= h else 0 for h in range(3)],
                         [v[i-h] if i >= h else 0 for h in range(3)])
            for i in range(d)]


def verify():
    # Complete local truth-table validation, with no shared update formula.
    truth_cases = 0
    for bits in itertools.product((0, 1), repeat=6):
        a, v = bits[:3], bits[3:]
        aa = sum(a[i] << (2-i) for i in range(3))
        vv = sum(v[i] << (2-i) for i in range(3))
        assert ((newton_step(aa, vv) >> 2) & 1) == scalar_newton(a, v)
        truth_cases += 1

    matrix_cases = 0
    for j in range(1, 5):
        for a in range(1, 1 << j, 2):
            matrix = local_matrix(a, j)
            for i, row in enumerate(matrix):
                assert row >> i == 1  # diagonal1, no entries above it
            for v in range(1, 1 << (j+1), 2):
                assert apply(matrix, v) == newton_step(a, v) % (1 << (j+1))
                matrix_cases += 1

    # Independently evolve three tiny finite strips using literal derivatives.
    # This is not a new singleton center census or a growing round experiment.
    query_cases = period_cases = 0
    for j in (1, 3, 5):
        d = j+1
        layers = [[1]+[0]*j for _ in range(3)]
        saved = [[list(row) for row in layers]]
        horizon = period_bound(3, j)
        for t in range(1, horizon+1):
            old = layers
            # A zero reference gives precisely the first additive Newton row.
            layers = [scalar_row([0]*d, old[0])]
            layers += [scalar_row(old[k-1], old[k]) for k in range(1, 3)]
            saved.append([list(row) for row in layers])
        for k in range(1, 4):
            p = period_bound(k, j)
            assert saved[p][k-1] == saved[0][k-1]
            period_cases += 1
            for t in sorted({0, 1, p-1, p, p+1, horizon}):
                expected = sum(b << i for i, b in enumerate(saved[t % p][k-1]))
                assert strip_query(k, t, j) == expected
                huge_t = t + p * (10**80 + 17)
                assert strip_query(k, huge_t, j) == expected
                query_cases += 2

    # Frobenius identity (I+K)^q=I+K^q is polynomial: cross terms vanish
    # for a power of2, and strictly lower triangular K has K^(j+1)=0.
    # Check the exponent arithmetic and exact recurrence, not a fitted period.
    for j in (0, 1, 2, 3, 4, 7, 8, 31, 32, 10**6):
        q = q_width(j)
        assert q >= j+1 and q & (q-1) == 0
        assert period_bound(1, j) == q
        for k in (2, 3, 5):
            assert period_bound(k, j) == (1 if j == 0 else
                   q * period_bound(k-1, j-1))

    return {"status": "exact controls pass; all-length proof in report",
            "local_truth_cases": truth_cases,
            "matrix_vector_cases": matrix_cases,
            "independent_strip_period_cases": period_cases,
            "small_and_81_digit_time_queries": query_cases,
            "P3_solved": False}


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    report = root / "docs/rule30/RESULTS-p3-newton-strip-floquet.md"
    result = {"verification": verify(), "source_sha256": {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__), report)}}
    artifact = Path(__file__).with_name("p3-newton-strip-floquet.json")
    artifact.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result["verification"], indent=2))
