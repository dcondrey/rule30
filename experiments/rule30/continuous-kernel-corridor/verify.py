"""Exact local controls for one-site propagation and kernel corridors.

Claim card: the report proves all-memory and all-site statements symbolically.
This checker audits numbered Rule 30 gates, inverse-reset orientation,
prefix-memory indices, finite sharp chains, and the Rule 90 negative control.
No finite test proves invariant-measure existence, kernel regularity, or an
actual singleton limit. The report compares the retained measure theorems.
Default execution is read-only; --write-receipt stamps only this package.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(test, message):
    if not test:
        raise AssertionError(message)


def gate(rule, left, center, right):
    return (rule >> (4 * left + 2 * center + right)) & 1


def memory(values):
    width = (len(values) - 1).bit_length()
    require(len(values) == 1 << width, "table length is not a power of two")
    for k in range(width + 1):
        if all(values[x] == values[x & ((1 << k) - 1)]
               for x in range(1 << width)):
            return k
    raise AssertionError("no prefix memory")


def transfer(values):
    width = (len(values) - 1).bit_length()
    out = []
    for x in range(1 << (width + 2)):
        bits = [(x >> j) & 1 for j in range(width + 2)]
        y = sum(gate(30, *bits[j:j + 3]) << j for j in range(width))
        out.append((-1 if bits[0] | bits[1] else 1) * values[y])
    return tuple(out)


def controls():
    inverse = []
    for y in (0, 1):
        mapping = []
        for b, c in product((0, 1), repeat=2):
            choices = [a for a in (0, 1) if gate(30, a, b, c) == y]
            require(len(choices) == 1, "left permutivity failed")
            mapping.append(2 * choices[0] + b)
        inverse.append(mapping)
    require(inverse == [[0, 2, 3, 3], [2, 0, 1, 1]], "inverse pair map")
    reset_outputs = []
    for boundary in range(4):
        state = boundary
        for y in reversed((0, 0, 1, 0)):
            state = inverse[y][state]
        reset_outputs.append(state)
    require(reset_outputs == [3] * 4, "spatial reset orientation")
    second_reset = []
    for boundary in range(4):
        state = boundary
        for y in reversed((1, 0, 1, 0)):
            state = inverse[y][state]
        second_reset.append(state)
    require(second_reset == [1] * 4, "second spatial reset orientation")
    wrong = []
    for boundary in range(4):
        state = boundary
        for y in (0, 0, 1, 0):
            state = inverse[y][state]
        wrong.append(state)
    require(len(set(wrong)) > 1, "wrong orientation not rejected")

    probability_checks = 0
    for p in (Q(1, 3), Q(1, 2), Q(2, 3)):
        for b, c in product((0, 1), repeat=2):
            actual = (1 - p) * gate(30, 0, b, c) + p * gate(30, 1, b, c)
            require(actual == (1 - p if b | c else p), "probability gate")
            require(min(p, 1 - p) <= actual <= max(p, 1 - p), "nonnull gate")
            probability_checks += 1

    sign_tables = zero_tables = 0
    for width in range(4):
        for table in product((-1, 1), repeat=1 << width):
            require(memory(transfer(table)) == memory(table) + 2,
                    "nonzero sign-table memory growth")
            sign_tables += 1
    for width in range(3):
        for table in product((-1, 0, 1), repeat=1 << width):
            if not any(table):
                continue
            require(memory(transfer(table)) == memory(table) + 2,
                    "table with zeros memory growth")
            zero_tables += 1

    chains = []
    for m in range(6):
        q = m // 2
        values = (1,) if m % 2 == 0 else (1, -1)
        memories = [memory(values)]
        for _ in range(q):
            values = transfer(values)
            memories.append(memory(values))
        require(memory(values) == m, "shorter nonzero corridor construction")
        require(all(b == a + 2 for a, b in zip(memories, memories[1:])),
                "shorter corridor memory sequence")
        chains.append({"memory_bound": m, "nonzero_successors": q,
                       "backward_memories": memories})

    periodic_controls = []
    for bits in ((0, 0, 1), (0, 1, 0)):
        output = tuple(gate(30, bits[i], bits[(i + 1) % 3], bits[(i + 2) % 3])
                       for i in range(3))
        sign = -1 if bits[0] | bits[1] else 1
        require(output == (1, 1, 1), "periodic common-output control")
        periodic_controls.append({"input": bits, "output": output, "sign": sign})
    require({entry["sign"] for entry in periodic_controls} == {-1, 1},
            "opposite-sign fiber control")

    # Four right outputs use five independent right inputs.
    outputs = {0: Counter(), 1: Counter()}
    mirror_checks = center_checks = 0
    for b in (0, 1):
        for r in product((0, 1), repeat=5):
            row = {0: b}
            for i, bit in enumerate(r, 1):
                row[i] = bit
                row[-i] = bit ^ (int(i % 3 != 0) & b)
            image = {i: gate(90, row[i - 1], row[i], row[i + 1])
                     for i in range(-4, 5)}
            require(image[0] == b, "Rule 90 center not fixed")
            center_checks += 1
            for i in range(1, 5):
                require(image[-i] == (image[i] ^ (int(i % 3 != 0) & b)),
                        "Rule 90 mirror relation")
                mirror_checks += 1
            outputs[b][tuple(image[i] for i in range(1, 5))] += 1
    for b in (0, 1):
        require(len(outputs[b]) == 16 and set(outputs[b].values()) == {2},
                "Rule 90 finite right output not uniform independently of B")
    for y in (0, 1):
        rule90_inverse = []
        for b, c in product((0, 1), repeat=2):
            a = [a for a in (0, 1) if gate(90, a, b, c) == y]
            require(len(a) == 1, "Rule 90 left-permutive control")
            rule90_inverse.append(2 * a[0] + b)
        require(len(set(rule90_inverse)) == 4, "Rule 90 inverse not a permutation")

    # Each finite cone is evaluated directly by the numbered truth table.
    cone_checks = 0
    for time in range(1, 4):
        for remainder in product((0, 1), repeat=2 * time):
            results = []
            for first in (0, 1):
                row = (first,) + remainder
                for _ in range(time):
                    row = tuple(gate(30, *row[i:i + 3])
                                for i in range(len(row) - 2))
                results.append(row[0])
            require(results[0] ^ results[1] == 1, "iterate lost left permutivity")
            cone_checks += 1

    return {
        "status": "PASS",
        "inverse_pair_edges": 8,
        "reset_boundary_controls": 8,
        "wrong_reset_orientation_rejected": True,
        "rational_probability_controls": probability_checks,
        "sign_valued_memory_tables": sign_tables,
        "additional_memory_tables_with_zero_allowed": zero_tables,
        "short_nonzero_corridors": chains,
        "opposite_sign_periodic_fiber_controls": periodic_controls,
        "rule90_center_controls": center_checks,
        "rule90_mirror_controls": mirror_checks,
        "rule90_uniform_output_words_per_B": 16,
        "iterate_leftmost_bit_controls": cone_checks,
        "scope": "Finite identity controls only; all-site and all-memory proofs "
                 "are written. The retained biased invariant-law construction is "
                 "a reviewed mathematical dependency, not a finite-check conclusion.",
    }


def fingerprint(path):
    raw = path.read_bytes()
    return {"path": path.name, "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    args = parser.parse_args()
    result = controls()
    result["sources"] = [fingerprint(HERE / "RESULTS.md"),
                         fingerprint(Path(__file__).resolve())]
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.write_receipt:
        (HERE / "verification.json").write_text(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
