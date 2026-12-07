#!/usr/bin/env python3
"""Scalar replay of degree witnesses and the Rule 90 algebraic control."""

from __future__ import annotations

import json

from c3_boundary_degree import cube, degree, source, transform
from constant_tail_ordered_matching import forced_trace
from constant_tail_scale import hard_core_extension_length
from constant_tail_zero_prefix_bitsliced import zero_prefix_bitsliced_graph
from rank_zero_separator import hard_core_prefixes
from rule90_control_on_c3 import (
    Rule,
    rule30_carry,
    rule90_carry,
    calibrate,
    forced_trace as permutation_trace,
)


def main():
    # Locate the first alpha-only failure by length, generator order, tail, row.
    first = None
    for n in range(1, 9):
        for word in hard_core_prefixes(n):
            for tail in (2, 3):
                # Independent scalar source/scenario traces.
                traces = [forced_trace((0,) * k + word[k:], tail) for k in range(n + 1)]
                survival = hard_core_extension_length(word, traces[0][0])
                for j in range(max(0, survival - int(tail == 3))):
                    values = [t[1][j].affine.alpha for t in traces]
                    edges = [k for k in range(n) if values[k] != values[k + 1]]
                    if max(edges, default=-1) < j:
                        first = {
                            "word": "".join(map(str, word)),
                            "tail": tail,
                            "row": j,
                            "survival": survival,
                            "alpha": values,
                            "full_support": sorted(
                                zero_prefix_bitsliced_graph(word, tail)[0][j]
                            ),
                        }
                        break
                if first:
                    break
            if first:
                break
        if first:
            break
    assert first["word"] == "21212122" and first["tail"] == 2 and first["row"] == 2
    print("alpha-only failure", json.dumps(first), flush=True)

    # A cubic coefficient of E_0 on the hard-core domain. All eight words
    # below are valid; the predicate is defined even on non-survival rows.
    coefficient = 0
    values = []
    for assignment in range(8):
        word = tuple(
            1 if i in (1, 3, 5) and (assignment >> ((i - 1) // 2)) & 1 else 2
            for i in range(7)
        )
        _, a = forced_trace(word, 2)
        _, b = forced_trace((0,) + word[1:], 2)
        value = int(a[0].affine != b[0].affine)
        coefficient ^= value
        values.append(["".join(map(str, word)), value])
    assert coefficient == 1
    print(
        "cubic coefficient of z1*z3*z5, n=7 tail=2 row=0",
        json.dumps(values),
        flush=True,
    )

    # Replay a highest-degree coefficient without the packed transform.
    # This nine-dimensional cube contains only hard-core words.
    for tail in (2, 3):
        coefficient = 0
        for assignment in range(1 << 9):
            word = tuple(
                1 if i % 2 and (assignment >> (i // 2)) & 1 else 2 for i in range(18)
            )
            _, a = forced_trace(word, tail)
            _, b = forced_trace((0,) + word[1:], tail)
            coefficient ^= int(a[0].affine != b[0].affine)
        assert coefficient == 1
        print(
            f"degree-9 coefficient z1*z3*...*z17, n=18 tail={tail} row=0: "
            "512 scalar evaluations, XOR=1 PASS",
            flush=True,
        )

    # H_49 at n=52 on the five valid length-three suffixes; prefix is zeroed
    # in every relevant scenario. Replay literal permutations via forced_trace.
    for suffix in hard_core_prefixes(3):
        word = (2,) * 49 + suffix
        maps = []
        for k in range(49, 53):
            _, steps = forced_trace((0,) * k + word[k:], 3)
            affine = steps[49].affine
            maps.append((affine.alpha, affine.beta, affine.gamma))
        h = int(any(a != b for a, b in zip(maps, maps[1:])))
        expected = 1 ^ int(suffix[0] == suffix[2] == 1)
        assert h == expected
        _, survival = zero_prefix_bitsliced_graph(word, 3)
        print(
            "n=52 tail=3 row=49",
            json.dumps(
                {
                    "suffix": "".join(map(str, suffix)),
                    "maps_k49_to_52": maps,
                    "H": h,
                    "survival": survival,
                }
            ),
            flush=True,
        )

    rule30 = Rule("rule30", rule30_carry)
    rule90 = Rule("rule90", rule90_carry)
    order, inverse = calibrate(rule30, 4)
    assert order and inverse
    for left in range(4):
        for right in range(4):
            assert rule90.cone_local(left, right) == left ^ right
    assert rule90.boundary == (3, 2, 1, 0)
    print(
        "Rule 90: all 16 cone entries equal left XOR right; Rule 30 graph calibration through n=4 PASS",
        flush=True,
    )
    checks = 0
    for n in range(1, 7):
        full, lower, variables, hc, weights = cube(n)
        degrees = []
        for tail in (2, 3):
            predicates = [0] * n
            support_predicates = [0] * n
            for index in range(1 << n):
                word = source(index, n)
                traces = [
                    permutation_trace(
                        rule90, (0,) * k + word[k:], tail, order, inverse
                    )[1]
                    for k in range(n + 1)
                ]
                for j in range(n):
                    value = int(traces[j][j] != traces[j + 1][j])
                    predicates[j] |= value << index
                    h = int(any(traces[k][j] != traces[k + 1][j] for k in range(j, n)))
                    support_predicates[j] |= h << index
                    checks += 1
            for bits in predicates + support_predicates:
                assert bits in (0, full)
                degrees.append(degree(transform(bits, lower), weights))
        print(
            f"Rule 90 n={n} E/H cube degree range={min(degrees)}..{max(degrees)}",
            flush=True,
        )
    print(f"Rule 90 scalar word/tail/row checks={checks} PASS")


if __name__ == "__main__":
    main()
