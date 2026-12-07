"""Exact bounded controls for the all-length P3 bulk-core identities.

The literal implementation deliberately does not purport to accelerate a
section. It verifies the algebra used by a separately charged block compiler.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import time

from p3_dyadic_sections import CHILDREN, g, independent_center, word_value
from p3_query_cone_rewrite import literal_core, literal_section


def h(x):
    return (x >> 2) ^ ((x >> 1) | x)


def iterate(function, x, count):
    for _ in range(count):
        x = function(x)
    return x


def zeros_section(word, count):
    for _ in range(count):
        word = literal_section(word, 0)
    return word


def q(word):
    return literal_core(word, True)


def r(word):
    return literal_core(word, False)


def literal_bulk(word, count):
    """Formula checker only: section evaluation here still advances 2*count times."""
    assert word and count >= 0
    expanded = zeros_section(word + "A" * count, 2 * count)
    assert expanded.startswith("A" * count)
    return expanded[count:]


def synchronization_certificate():
    rows = []
    for letter, a, b in itertools.product("ABC", range(2), range(2)):
        after = CHILDREN[CHILDREN[letter][a]][b]
        expected = "C" if b else ("B" if a else "A")
        assert after == expected
        rows.append({"letter": letter, "input_low_first": [a, b], "section": after})
    return rows


def verify():
    started = time.monotonic()
    synchronizing = synchronization_certificate()
    word_cases = bulk_cases = value_cases = quotient_cases = 0
    for length in range(1, 4):
        for letters in itertools.product("ABC", repeat=length):
            word = "".join(letters)
            value = word_value(word, 0)
            assert q(word) == zeros_section(word + "A", 2)[1:]
            assert q(word)[0] == word[0]
            assert word_value(q(word), 0) == h(value)
            assert word_value(r(word), 0) == h(value & ~1)
            word_cases += 1
            for count in range(5):
                qw = iterate(q, word, count)
                rw = iterate(r, word, count)
                assert literal_bulk(word, count) == qw
                bulk_cases += 1
                got = word_value(qw, 0)
                assert got == iterate(h, value, count)
                assert got == iterate(g, value, count) >> (2 * count)
                value_cases += 1
                assert (word_value(rw, 0) >> 1) == (got >> 1)
                quotient_cases += 1

    local_cases = 0
    commutator_rows = []
    for x in range(8):
        a, b, c = x & 1, (x >> 1) & 1, (x >> 2) & 1
        expected = (a | b) | ((c & (a ^ b)) << 1)
        assert h(g(x)) ^ g(h(x)) == expected
        commutator_rows.append({"input_low_three": x, "xor": expected})
    # Finite controls of the displayed local formulas; the report proves that
    # no higher bits enter the commutator and that shifts commute at all widths.
    for x in range(32):
        assert h(x) == (g(x) >> 2)
        assert h(x & ~1) == h(x) ^ int(x % 4 == 1)
        for shift in range(4):
            assert h(x >> shift) == h(x) >> shift
            local_cases += 1
        for count in range(5):
            assert iterate(h, x, count) == iterate(g, x, count) >> (2 * count)
            local_cases += 1

    seed_word = "CCCC"
    assert word_value(seed_word, 0) == 200
    assert q(seed_word) == "CACA"
    x = word_value(q(seed_word), 0)
    assert x == 222
    pair = (h(g(x)), g(h(x)))
    assert pair == (891, 888)
    orbit = []
    for count in range(7):
        orbit.append({"following_H_steps": count, "left": pair[0],
                      "right": pair[1], "xor": pair[0] ^ pair[1]})
        pair = h(pair[0]), h(pair[1])
    assert (orbit[2]["left"], orbit[2]["right"]) == (889, 891)
    assert orbit[6]["left"] == orbit[2]["left"]
    assert orbit[6]["right"] == orbit[2]["right"]
    assert all(row["xor"] == 2 for row in orbit[2:])
    # Verify every edge of the exact cycle, including its return edge.
    cycle = [(row["left"], row["right"]) for row in orbit[2:6]]
    for index, (left, right) in enumerate(cycle):
        assert (h(left), h(right)) == cycle[(index + 1) % len(cycle)]

    caution = {"word": "CA", "value": word_value("CA", 0),
               "Q_word": q("CA"), "R_word": r("CA"),
               "Q_value": word_value(q("CA"), 0),
               "R_value": word_value(r("CA"), 0)}
    assert caution["Q_value"] == 12 and caution["R_value"] == 13

    # Existing tiny singleton queries validate the new unified-Q readout.
    # No prefix generation or new census is performed.
    queries = []
    for n in (0, 1, 2, 3, 4, 5, 8, 9):
        if n == 0:
            answer, count, index = 1, 0, 0
        else:
            half = n // 2
            count = half if n & 1 else half - 1
            index = 0 if n & 1 else 1
            core = literal_bulk("C" * (half + 1), count)
            answer = (word_value(core, 0) >> index) & 1
        assert answer == independent_center(n)
        queries.append({"n": n, "Q_iterations": count,
                        "final_bit_index": index, "center": answer})
    return {"two_bit_synchronization": synchronizing,
            "arbitrary_word_cases": word_cases, "literal_bulk_identities": bulk_cases,
            "integer_semiconjugacy_controls": value_cases,
            "Q_R_high_bit_quotient_controls": quotient_cases,
            "local_shift_and_iteration_controls": local_cases,
            "commutator_local_table": commutator_rows,
            "actual_seed_core_commutator_witness": {
                "initial_word": seed_word, "initial_value": 200,
                "one_Q_word": "CACA", "one_Q_value": x,
                "left_order": "H(G(x))", "right_order": "G(H(x))",
                "common_H_orbit": orbit,
                "cycle_start": 2, "cycle_length": 4,
                "persistent_differing_bit": 1},
            "root_bit_caution": caution, "unified_Q_query_controls": queries,
            "elapsed_seconds": time.monotonic() - started}


def main():
    here = Path(__file__).resolve()
    report = here.parents[2] / "docs/rule30/RESULTS-p3-bulk-core-formula.md"
    paths = [here, here.with_name("p3_dyadic_sections.py"),
             here.with_name("p3_query_cone_rewrite.py"), report]
    result = {"schema": "rule30.p3-bulk-core-formula.v1",
              "status": "Exact bulk word identity and integer semiconjugacy; no sublinear cost bound",
              "all_length_proof": "docs/rule30/RESULTS-p3-bulk-core-formula.md",
              "verification": verify(),
              "source_sha256": {str(p.relative_to(here.parents[2])):
                                hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
              "literal_verifier_is_accelerator": False,
              "sublinear_algorithm_proved": False,
              "period_exclusion_proved": False}
    here.with_name("p3-bulk-core-formula.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "bulk_identities": result["verification"]["literal_bulk_identities"],
                      "commutator_cycle_length": 4,
                      "seconds": result["verification"]["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
