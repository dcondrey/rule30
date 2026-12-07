"""Independent finite controls for the zero-loop sofic support theorem."""

import hashlib
import json
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent


def local(rule, a, b, c):
    return (rule >> (4 * a + 2 * b + c)) & 1


def step(row, rule):
    if not row:
        return set()
    return {i for i in range(min(row) - 1, max(row) + 2)
            if local(rule, int(i - 1 in row), int(i in row), int(i + 1 in row))}


def zero_cycles(vertices, edges):
    incoming = {}
    for u, label, v in edges:
        assert (v, label) not in incoming
        incoming[v, label] = u
    cycles = set()
    for start in vertices:
        path = []
        v = start
        while v not in path and (v, 0) in incoming:
            path.append(v)
            v = incoming[v, 0]
        if v in path:
            cycle = path[path.index(v):]
            cycles.add(min(tuple(cycle[k:] + cycle[:k]) for k in range(len(cycle))))
    return sorted(cycles)


def accepts(vertices, edges, word):
    active = set(vertices)
    for bit in word:
        active = {v for u, label, v in edges if u in active and label == int(bit)}
    return bool(active)


def characteristic(row, rule):
    return {i - 1 for i in step(row, rule) if i >= 1}


def pf_weight_check(vertices, edges, powers, square):
    def power(k):
        a, b = 1, 0
        for _ in range(k):
            a, b = b * square[0], a + b * square[1]
        return a, b

    for v in vertices:
        incoming = [power(powers[u]) for u, _, target in edges if target == v]
        total = tuple(sum(x[k] for x in incoming) for k in (0, 1))
        assert total == power(powers[v] + 1)


def prefix_holonomy_controls():
    for a, b in product((0, 1), repeat=2):
        assert (a | b) ^ ((a ^ 1) | b) == 1 ^ b

    def period(row):
        original = set(row)
        value = set(row)
        for count in range(1, 33):
            packed = sum(1 << i for i in value)
            expected = packed ^ ((packed >> 1) | (packed >> 2))
            value = characteristic(value, 30)
            assert sum(1 << i for i in value) == expected
            if value == original:
                return count
        raise AssertionError("targeted holonomy control exceeded its period bound")

    def extensions(row, bits):
        values = [period(row)]
        for bit in bits:
            row = {i + 1 for i in row} | ({0} if bit else set())
            values.append(period(row))
        return values

    even_controls = []
    fixed_controls = []
    for bits in product((0, 1), repeat=3):
        values = extensions({2}, bits)
        assert values == [2, 4, 8, 8]
        even_controls.append({"prepended_bits_v_u_w": bits, "periods": values})
        for b in (0, 1):
            values = extensions({0} if b else set(), bits)
            assert values[0] == 1
            assert not (values[1] == 2 and values[2] == 4)
            assert values[3] <= 4
            fixed_controls.append({"fixed_tail_bit": b,
                                   "prepended_bits_v_u_w": bits, "periods": values})
    return {"complementary_or_gate_cases": 4,
            "finite_period_two_tail": "0010^infinity",
            "all_three_bit_extensions": even_controls,
            "fixed_tail_extensions": fixed_controls,
            "scope": "Independent numbered-rule orbit checks; all-period and all-iterate claims use the written holonomy proof."}


def main():
    even_v = ["A", "B"]
    even_e = [("A", 0, "A"), ("A", 1, "B"), ("B", 1, "A")]
    pair_v = ["A", "B0", "B1"]
    pair_e = [("A", 0, "B0"), ("B0", 0, "A"),
              ("A", 1, "B1"), ("B1", 1, "A")]
    assert zero_cycles(even_v, even_e) == [("A",)]
    assert zero_cycles(pair_v, pair_e) == [("A", "B0")]
    pf_weight_check(even_v, even_e, {"A": 1, "B": 0}, (1, 1))
    pf_weight_check(pair_v, pair_e, {"A": 1, "B0": 0, "B1": 0}, (2, 0))

    forbidden = []
    for k in range(8):
        word = "0" + "1" * (2 * k + 1) + "0"
        assert not accepts(even_v, even_e, word)
        assert accepts(even_v, even_e, word[1:])
        assert accepts(even_v, even_e, word[:-1])
        forbidden.append(word)
    assert accepts(even_v, even_e, "001100")
    out = step({0, 1}, 30)
    assert out == {-1, 0, 2}
    assert "".join(str(int(i in out)) for i in range(1, 4)) == "010"
    assert not accepts(even_v, even_e, "010")

    for a, b, c in product((0, 1), repeat=3):
        row = {i for i, bit in [(-2, a), (-1, a), (0, b), (1, b), (2, c), (3, c)] if bit}
        out90 = step(row, 90)
        assert int(-1 in out90) == int(0 in out90) == (a ^ b)
        assert int(1 in out90) == int(2 in out90) == (b ^ c)
        assert local(240, a, b, c) == a

    periods = []
    for n in range(17):
        original = {n, n + 1}
        row = characteristic(original, 90)
        period = 1
        while row != original:
            assert period < 32
            row = characteristic(row, 90)
            period += 1
        size = (n + 1) // 2 + 1
        expected = 1 << (size - 1).bit_length()
        assert period == expected
        assert characteristic(original, 240) == original
        periods.append(period)
    for n in range(len(periods) - 1):
        if periods[n + 1] == 2 * periods[n]:
            assert n % 2 == 0

    powers = {"A": 1, "B0": 0, "B1": 0}
    reverse_exponents = {v: powers[u] - 1 - powers[v]
                         for u, label, v in pair_e if label == 0}
    assert reverse_exponents == {"A": -2, "B0": 0}
    assert sum(reverse_exponents.values()) == -2
    pair_reverse = {v: [1, 2 ** (-exponent // 2)]
                    for v, exponent in reverse_exponents.items()}
    holonomy = prefix_holonomy_controls()
    receipt = {
        "status": "passed",
        "zero_cycles": {"even_one_runs": zero_cycles(even_v, even_e),
                        "duplicated_pairs": zero_cycles(pair_v, pair_e)},
        "minimal_forbidden_controls": forbidden,
        "rule30_even_run_violation": {"input": [0, 1], "output": [-1, 0, 2],
                                      "forbidden_word": "010", "at_sites": [1, 2, 3]},
        "rule90_pairing_local_cases": 8,
        "rule240_truth_table_cases": 8,
        "rule90_pair_tail_periods_n_0_through_16": periods,
        "pair_reverse_zero_probabilities": pair_reverse,
        "pair_reverse_zero_block_probability": [1, 2],
        "even_run_PF_polynomial": "lambda^2-lambda-1",
        "even_run_reverse_zero_probability": "1/lambda",
        "three_prefix_holonomy_controls": holonomy,
        "written_proof_scope": {
            "proved": "All p>=1 for irreducible binary sofic supports with a finite left-resolving presentation whose zero cycles are all self-loops, assuming zero belongs to the support and F^p(X) subseteq X.",
            "longer_zero_cycles": "General invariant-sofic extension remains open; one finite-tail return cannot be transitive on d>=3 preceding bits, so multiple compatible return maps or another mechanism are required.",
            "prefix_holonomy": "After two consecutive G prefix doublings from base period Q, the third doubles iff Q is odd. No finite tail has three consecutive prefix doublings under G or any positive iterate G^p.",
            "finite_checks_are_not_uniform_proof": True,
            "prizes_remain_open": ["P1", "P2", "P3"]},
        "artifacts": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                      for name in ("RESULTS.md", "verify.py")}}
    (HERE / "verification.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "passed", "rule90_pairing_local_cases": 8,
                      "period_controls": len(periods), "minimal_forbidden_controls": len(forbidden),
                      "even_holonomy_controls": len(holonomy["all_three_bit_extensions"]),
                      "fixed_tail_controls": len(holonomy["fixed_tail_extensions"])}))


if __name__ == "__main__":
    main()
