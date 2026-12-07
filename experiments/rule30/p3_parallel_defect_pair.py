"""Exact parallel-pair commutator closure and shared inverse-orbit evaluation.

All arithmetic in guard coefficients is over F2.  This verifies a family of
group expressions, not a Rule30 trajectory census or a norm collection bound.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


def raw_a(value: int, width: int, inverse: bool = False) -> int:
    """Independent binary Mealy action, with input-decoded inverse states."""
    toggles = (0, 1, 1)
    successors = ((0, 2), (0, 2), (1, 2))
    state = result = 0
    for j in range(width):
        supplied = (value >> j) & 1
        source = supplied ^ toggles[state] if inverse else supplied
        result |= (source if inverse else source ^ toggles[state]) << j
        state = successors[state][source]
    return result


def checked_pair(pair) -> tuple[int, int]:
    a, b = pair
    if a not in (0, 1) or b not in (0, 1):
        raise ValueError("Both guard coefficients must be Boolean")
    return int(a), int(b)


def next_pair(a: int, b: int, u: int, v: int, previous: int,
              current: int, following: int) -> tuple[int, int]:
    """a,b are inverse-input guards; u,v are current-input guards."""
    delta = v ^ (u & (1 ^ previous))
    h = (b & u) ^ (a & delta)
    j = b & ((delta & (1 ^ current ^ u ^ a)) ^ (u & following))
    return h, j


def iterated_guards(position: int, depth: int, value: int, initial_guard):
    """Share the one actual inverse orbit; never build a full guard table.

    Return the guard pair and exact scalar-operation counters.  Python integer
    scans/allocations are separate from the scalar bit-array work count.
    """
    if min(position, depth, value) < 0:
        raise ValueError("Nonnegative position, depth and input required")
    width = position + 2 * depth
    mask = (1 << width) - 1
    orbit = [value & mask]
    for _ in range(depth):
        orbit.append(raw_a(orbit[-1], width, True))
    lowmask = (1 << position) - 1
    current = [checked_pair(initial_guard(x & lowmask)) for x in orbit]
    updates = 0
    for layer in range(depth):
        p = position + 2 * layer
        following_layer = []
        for time in range(len(current) - 1):
            x = orbit[time + 1]
            a, b = current[time + 1]
            u, v = current[time]
            previous = (x >> (p - 1)) & 1 if p else 0
            following_layer.append(next_pair(a, b, u, v, previous,
                                              (x >> p) & 1, (x >> (p + 1)) & 1))
            updates += 1
        current = following_layer
    assert len(current) == 1
    return current[0], {"inverse_prefix_width": width,
                        "inverse_passes": depth,
                        "scalar_inverse_bit_steps": depth * width,
                        "initial_guard_calls": depth + 1,
                        "pair_updates": updates}


def marked(position: int, depth: int, bit: int, value: int, initial_guard) -> int:
    """Marked output; callers charge supplied-bit access and guard work."""
    if min(position, depth, bit, value) < 0:
        raise ValueError("Nonnegative indices and input required")
    answer = (value >> bit) & 1
    target = position + 2 * depth
    if bit in (target, target + 1):
        pair, _ = iterated_guards(position, depth, value, initial_guard)
        answer ^= pair[bit - target]
    return answer


def zero_marked(position: int, depth: int, bit: int, initial_guard) -> int:
    """One paid initial-guard call, then only binary-index arithmetic."""
    if min(position, depth, bit) < 0:
        raise ValueError("Nonnegative indices required")
    a, b = checked_pair(initial_guard(0))
    if depth:
        b &= 1 ^ a
    target = position + 2 * depth
    return a if bit == target else b if bit == target + 1 else 0


def raw_word(position: int, depth: int, value: int, width: int,
             initial_guard, inverse: bool = False) -> int:
    """Literal signed commutator oracle, not assuming descendant involutions."""
    if depth == 0:
        a, b = checked_pair(initial_guard(value & ((1 << position) - 1)))
        return value ^ (a << position) ^ (b << (position + 1))

    def child(x, invert):
        return raw_word(position, depth - 1, x, width, initial_guard, invert)

    def conjugate(x, invert):
        x = raw_a(x, width, True)
        return raw_a(child(x, invert), width)

    actions = ((conjugate, True), (child, True), (conjugate, False), (child, False)) if inverse else (
        (child, True), (conjugate, True), (child, False), (conjugate, False))
    for action, invert in actions:
        value = action(value, invert)
    return value


def verify_local() -> int:
    cases = 0
    # Guards at the input and inverse input are allowed to be independent.
    # This is stronger than the compatibility constraints of any actual f,g.
    for previous2, previous1, a, b, u, v in itertools.product((0, 1), repeat=6):
        def forward(x):
            low, mid, y = previous2, previous1, 0
            for j in range(4):
                z = (x >> j) & 1
                y |= (z ^ (mid | low)) << j
                low, mid = mid, z
            return y

        def inverse(y):
            low, mid, x = previous2, previous1, 0
            for j in range(4):
                z = ((y >> j) & 1) ^ (mid | low)
                x |= z << j
                low, mid = mid, z
            return x

        def gamma(y):
            return forward(inverse(y) ^ a ^ (b << 1))

        def gate(y):
            return y ^ u ^ (v << 1)

        for y in range(16):
            x = inverse(y)
            h, j = next_pair(a, b, u, v, previous1, x & 1, (x >> 1) & 1)
            actual = gamma(gate(gamma(gate(y))))
            assert actual == y ^ (h << 2) ^ (j << 3)
            cases += 1
    return cases


def verify_three_bit_boundary() -> dict:
    """A named width-three extension fails, with a complete support bound."""
    def commutator(value, width):
        def gamma(x):
            return raw_a(raw_a(x, width, True) ^ 5, width)
        return gamma(gamma(value ^ 5) ^ 5)

    assert commutator(0, 5) == commutator(0, 12) == 28
    assert commutator(28, 5) == commutator(28, 12) == 16
    # The full action fixes all bits from5 onward, including this high control.
    assert commutator(1 << 10, 12) == (1 << 10) | 28
    return {"initial_gate": "x XOR5", "complete_support_bits": 5,
            "commutator_at_zero": 28, "commutator_at_28": 16,
            "commutator_squared_at_zero": 16,
            "conclusion": "Not an involution; unchanged parallel-independent band closure fails at width3"}


def verify() -> dict:
    local = verify_local()
    controls = 0
    guards = [lambda x: (0, 0), lambda x: (1, 0), lambda x: (0, 1),
              lambda x: (1, 1), lambda x: (x.bit_count() & 1, x & 1),
              lambda x: (1 ^ (x & 1), (x >> 1) & 1)]
    sharing = []
    for position in range(3):
        for depth in range(4):
            target = position + 2 * depth
            width = target + 5
            for initial_guard in guards:
                for value in sorted({0, 1, 2, 3, 5, 14, 50,
                                     (1 << (target + 3)) | 3}):
                    value &= (1 << width) - 1
                    pair, stats = iterated_guards(position, depth, value, initial_guard)
                    expected = value ^ (pair[0] << target) ^ (pair[1] << (target + 1))
                    assert raw_word(position, depth, value, width, initial_guard) == expected
                    assert raw_word(position, depth, value, width, initial_guard, True) == expected
                    assert stats["pair_updates"] == depth * (depth + 1) // 2
                    assert stats["initial_guard_calls"] == depth + 1
                    for bit in (target, target + 1):
                        assert marked(position, depth, bit, value, initial_guard) == ((expected >> bit) & 1)
                    controls += 2
            sharing.append({"position": position, "depth": depth, **stats})

    xor3 = lambda _: (1, 1)
    selected = []
    for depth, value, expected in ((3, 14, 142), (3, 50, 178), (4, 50, 562),
                                    (5, 222, 222)):
        pair, _ = iterated_guards(0, depth, value, xor3)
        width = 2 * depth + 5
        actual = raw_word(0, depth, value, width, xor3)
        assert actual == expected
        assert raw_word(0, depth, value, width, xor3, True) == expected
        selected.append({"depth": depth, "input": value, "guard_pair": list(pair),
                         "complete_output": actual})
    assert raw_a(14, 12) == 50 and raw_a(50, 12) == 222

    zero_controls = 0
    for a, b in itertools.product((0, 1), repeat=2):
        for position in (0, 2):
            for depth in (0, 1, 2, 3):
                initial_guard = lambda _, a=a, b=b: (a, b)
                pair, _ = iterated_guards(position, depth, 0, initial_guard)
                assert pair == (a, b if depth == 0 else b & (1 ^ a))
                for bit in (position + 2 * depth, position + 2 * depth + 1):
                    assert zero_marked(position, depth, bit, initial_guard) == pair[bit - position - 2 * depth]
                    zero_controls += 1
    huge = 10 ** 1000
    calls = []
    assert zero_marked(huge, huge, 3 * huge, lambda x: calls.append(x) or (1, 1)) == 1
    assert calls == [0]
    assert zero_marked(huge, huge, 3 * huge + 1, xor3) == 0

    root = Path(__file__).resolve().parents[2]
    paths = [Path(__file__).resolve(), root / "docs/rule30/RESULTS-p3-parallel-defect-pair.md"]
    return {"status": "PASS", "scope": "All-length pair-band commutator closure and shared guard evaluation; no ordered-norm/P3 work bound",
            "complete_local_cases": local, "raw_forward_inverse_word_checks": controls,
            "shared_evaluation_controls": sharing, "xor3_directed_controls": selected,
            "three_bit_band_counterexample": verify_three_bit_boundary(),
            "zero_guard_controls": zero_controls,
            "large_zero_query": {"index_bit_length": huge.bit_length(), "initial_guard_calls": 1,
                                 "large_output_or_prefix_mask_constructed": False},
            "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-parallel-defect-pair.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "local_cases": result["complete_local_cases"],
                      "raw_word_checks": result["raw_forward_inverse_word_checks"]}))
