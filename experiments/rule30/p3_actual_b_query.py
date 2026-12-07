"""Exact singleton-center readout from one digit of an itinerary B power.

Both parities need no separate inverse-prefix observer. PowerSections is
reused unchanged, and its still-linear digit advances and construction
counters are retained. The all-length proof is in the companion report.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import independent_center
from p3_itinerary_conjugacy import k_word_prefix, phi_prefix
from p3_power_node_sections import PowerSections


def g(x):
    return x ^ ((x << 1) | (x << 2))


def b(x):
    return g(x) ^ 1


def c(x):
    return g(x) ^ (3 - 2 * (x & 1))


def hmap(x):
    return (x >> 2) ^ ((x >> 1) | x)


def duplicate_low(x):
    return 2 * x + (x & 1)


def query(n):
    """Exact query, retaining power nodes and every ordered section seam."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("Expected a nonnegative integer index")
    if n < 2:
        return 1, {"n": n, "zero_sections": 0, "boundary_value": True}
    half, bit = n // 2, n & 1
    exponent, advances = half + 1 + bit, half - 1
    arena = PowerSections()
    node = arena.power(arena.leaves["B"], exponent)
    initial_nodes = len(arena.nodes)
    for _ in range(advances):
        node = arena.section(node, 0)
    digit = arena.nodes[node][1][0]
    return (digit >> bit) & 1, {
        "n": n, "zero_sections": advances, "B_exponent": exponent,
        "selected_digit_position": advances, "selected_bit": bit,
        "initial_nodes": initial_nodes, "constructed_nodes": len(arena.nodes),
        "power_nodes": sum(item[0][0] == "power" for item in arena.nodes),
        "distinct_section_contexts": len(arena.cache),
        "section_requests": arena.section_requests,
        "concat_requests": arena.concat_requests,
        "power_requests": arena.power_requests,
        "permutation_entries_composed": arena.permutation_entries,
        "power_orbit_steps": arena.power_orbit_steps,
        "division_operand_bits": arena.division_operand_bits,
        "exponent_arithmetic_operand_bits": arena.exponent_arithmetic_bits,
        "logical_node_metadata_bits": arena.metadata_bits(),
        "final_root_digit": digit,
    }


def local_certificate():
    """Complete truth tables for all boundary and generic bulk cases.

    For C F=F B, output bits0,1,2 are boundary cases; bit3 represents
    every j>=3 after relabeling three consecutive independent input bits.
    For H F=(B>>1), bit0 is the boundary and bit1 is the generic case.
    The bit functions below use local truth tables, independently of the
    integer maps. A report proof justifies the indicated translation.
    """
    def bit(word, j):
        return 0 if j < 0 else (word >> j) & 1

    def gb(word, j):
        return bit(word, j) ^ (bit(word, j - 1) | bit(word, j - 2))

    def bb(word, j):
        return gb(word, j) ^ int(j == 0)

    def fb(word, j):
        return bit(word, 0 if j == 0 else j - 1)

    rows = []
    for j in range(4):
        needed = max(1, j)
        for word in range(1 << needed):
            left = fb(word, j) ^ ((fb(word, j - 1) if j >= 1 else 0)
                                     | (fb(word, j - 2) if j >= 2 else 0))
            left ^= int(j == 0) ^ ((1 ^ fb(word, 0)) if j == 1 else 0)
            right = bb(word, 0 if j == 0 else j - 1)
            assert left == right
            rows.append({"identity": "C0 F=F B0", "output_bit": j,
                         "input_assignment": word, "value": left})
    for j in (0, 1):
        for word in range(1 << (j + 2)):
            left = fb(word, j + 2) ^ (fb(word, j + 1) | fb(word, j))
            right = bb(word, j + 1)
            assert left == right
            rows.append({"identity": "H F=R B0", "output_bit": j,
                         "input_assignment": word, "value": left})
    return rows


def verify():
    local = local_certificate()
    boundary_controls = []
    for x in (0, 1, 2, 3, 5, 12, 55, 891, (1 << 61) + 3):
        assert c(duplicate_low(x)) == duplicate_low(b(x))
        assert hmap(duplicate_low(x)) == b(x) >> 1
        boundary_controls.append(str(x))
    actual_identities = []
    for exponent in (0, 1, 2, 3, 6, 10):
        bx = cx = 0
        for _ in range(exponent):
            bx, cx = b(bx), c(cx)
        assert cx == duplicate_low(bx)
        assert bx & 1 == exponent & 1
        assert hmap(cx) == b(bx) >> 1
        # Independent K digit engine checks the encoded next-time identity.
        precision = 5
        encoded_c = k_word_prefix("C" * exponent, 0, precision + 1)
        encoded_b = k_word_prefix("B" * (exponent + 1), 0, precision + 1)
        j_output = []
        for position in range(precision):
            current = (encoded_b >> (2 * position)) & 3
            next_low = (encoded_b >> (2 * (position + 1))) & 1
            j_output.append((current >> 1) + 2 * (next_low ^ int(current != 0)))
        j_value = sum(digit << (2 * j) for j, digit in enumerate(j_output))
        assert encoded_c >> 2 == j_value
        assert phi_prefix(cx, precision + 1)[0] == encoded_c
        actual_identities.append({"exponent": exponent, "C0_iterate": str(cx),
                                  "B0_iterate": str(bx), "encoded_precision": precision})
    queries = []
    for n in (0, 1, 2, 3, 8, 17, 32):
        answer, stats = query(n)
        baseline, old = PowerSections().query(n)
        assert answer == baseline == independent_center(n)
        queries.append({"center": answer, **stats,
                        "C_baseline_zero_sections": old["zero_sections"],
                        "C_baseline_constructed_nodes": old.get("constructed_nodes", 4),
                        "C_baseline_distinct_section_contexts": old.get("distinct_section_contexts", 0)})
    return {"local_truth_table_rows": local, "integer_boundary_controls": boundary_controls,
            "actual_iterate_identities": actual_identities, "singleton_queries": queries}


def main():
    here = Path(__file__).resolve()
    report = here.parents[2] / "docs/rule30/RESULTS-p3-actual-b-query.md"
    sources = [here, report, here.with_name("p3_power_node_sections.py"),
               here.with_name("p3_quaternary_section_query.py"),
               here.with_name("p3_dyadic_sections.py"),
               here.with_name("p3_itinerary_conjugacy.py")]
    result = {"schema": "rule30.p3-actual-b-query.v1", "verification": verify(),
              "source_sha256": {str(p.relative_to(here.parents[2])):
                                hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
              "proved_formula": "c_(2h+e)=bit_e(digit_(h-1)(B^(h+1+e)(0))), h>=1,e=0,1",
              "odd_prefix_observer_required": False,
              "sublinear_singleton_algorithm_proved": False,
              "scope": "Exact marked-query reduction and evaluator; linear zero-section advances remain."}
    here.with_name("p3-actual-b-query.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "local_truth_table_rows": len(result["verification"]["local_truth_table_rows"]),
                      "singleton_queries": result["verification"]["singleton_queries"]}, indent=2))


if __name__ == "__main__":
    main()
