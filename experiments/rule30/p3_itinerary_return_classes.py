"""Exact finite certificates for itinerary return classes and guarded queries.

The finite permutations certify an all-length conjugacy obstruction; they
are not a census of singleton histories. Query reductions retain their guards.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import time


PERMS = {"A": (0, 3, 2, 1), "B": (1, 2, 3, 0), "C": (3, 2, 1, 0)}
FOLLOW = ("A", "B", "C", "C")


def root(word):
    result = list(range(4))
    for letter in word:
        result = [PERMS[letter][digit] for digit in result]
    return result


def section(word, digit):
    out = []
    for letter in word:
        digit = PERMS[letter][digit]
        out.append(FOLLOW[digit])
    return "".join(out), digit


def cycles(permutation):
    assert sorted(permutation) == list(range(len(permutation)))
    seen, result = set(), []
    for point in range(len(permutation)):
        if point in seen:
            continue
        current, cycle = point, []
        while current not in seen:
            seen.add(current)
            cycle.append(current)
            current = permutation[current]
        assert current == point
        result.append(cycle)
    return result


def first_return(word, digit):
    orbit, sections = [], []
    current = digit
    while current not in orbit:
        orbit.append(current)
        child, current = section(word, current)
        sections.append(child)
    assert current == digit
    result = "".join(sections)
    assert (result, digit) == section(word * len(orbit), digit)
    return {"word": word, "initial_digit": digit, "root_orbit": orbit,
            "return_section": result, "section_root_permutation": root(result)}


def arithmetic_apply(word, value, digits):
    """Independent explicit-prefix engine, using affine output formulas."""
    incoming = [(value >> (2 * j)) & 3 for j in range(digits)]
    for letter in word:
        state, output = letter, []
        for digit in incoming:
            emitted = ((-digit) if state == "A" else (digit + 1) if state == "B"
                       else (3 - digit)) % 4
            output.append(emitted)
            state = "A" if emitted == 0 else "B" if emitted == 1 else "C"
        incoming = output
    return sum(digit << (2 * j) for j, digit in enumerate(incoming))


def finite_permutation(word, digits):
    permutation = [arithmetic_apply(word, value, digits) for value in range(4 ** digits)]
    cs = cycles(permutation)
    return {"word": word, "digits": digits, "permutation": permutation,
            "cycles": cs, "cycle_lengths": sorted(map(len, cs))}


def inverse_a_digit(previous, current):
    return ((-current) if previous == 0 else (current - 1) if previous == 1
            else (3 - current)) % 4


def inverse_a_prefix(value, digits):
    previous, output = 0, []
    for j in range(digits):
        current = (value >> (2 * j)) & 3
        output.append(inverse_a_digit(previous, current))
        previous = current
    return sum(digit << (2 * j) for j, digit in enumerate(output))


def gamma_step(previous, current):
    return (previous >> 1) + 2 * ((current & 1) ^ int(previous != 0))


def gamma_prefix(value, digits):
    previous, output = 0, []
    for j in range(digits):
        current = (value >> (2 * j)) & 3
        output.append(gamma_step(previous, current))
        previous = current
    return sum(digit << (2 * j) for j, digit in enumerate(output))


def gamma_inverse_prefix(value, digits):
    """Recover n input digits from 2n+1 output bits; actual prefix work is retained."""
    assert value % 2 == 0
    previous_low, output = 0, []
    for j in range(digits):
        current = (value >> (2 * j)) & 3
        low = (current >> 1) ^ (previous_low | (current & 1))
        high = (value >> (2 * (j + 1))) & 1
        output.append(low + 2 * high)
        previous_low = low
    return sum(digit << (2 * j) for j, digit in enumerate(output))


def gamma_intertwining_certificate():
    """Complete Mealy bisimulation, with independent arithmetic edge checking."""
    def state_step(state, digit, independent=False):
        if independent:
            emitted = ((-digit) if state == "A" else (digit + 1) if state == "B"
                       else (3 - digit)) % 4
        else:
            emitted = PERMS[state][digit]
        return emitted, FOLLOW[emitted]
    def joint_step(key, digit, independent=False):
        # Left is Gamma after chronological CA. Right is BB after Gamma.
        c_state, a_state, left_previous, right_previous, b1, b2 = key
        first, c_next = state_step(c_state, digit, independent)
        second, a_next = state_step(a_state, first, independent)
        left_output = gamma_step(left_previous, second)
        entered = gamma_step(right_previous, digit)
        middle, b1_next = state_step(b1, entered, independent)
        right_output, b2_next = state_step(b2, middle, independent)
        nxt = (c_next, a_next, second, digit, b1_next, b2_next)
        return left_output, right_output, nxt
    initial = ("C", "A", 0, 0, "B", "B")
    queue, seen, rows = [initial], {initial: 0}, []
    for key in queue:
        edges = []
        for digit in range(4):
            left, right, nxt = joint_step(key, digit)
            assert left == right
            if nxt not in seen:
                seen[nxt] = len(queue)
                queue.append(nxt)
            edges.append({"input_digit": digit, "common_output": left, "next_state": seen[nxt]})
        rows.append({"joint_state": list(key), "edges": edges})
    assert len(rows) == len(queue)
    for row in rows:
        for edge in row["edges"]:
            left, right, nxt = joint_step(tuple(row["joint_state"]), edge["input_digit"], True)
            assert left == right == edge["common_output"]
            assert tuple(rows[edge["next_state"]]["joint_state"]) == nxt
    return {"initial_state_index": 0, "rows": rows,
            "closed_joint_states": len(rows), "checked_edges": 4 * len(rows)}


def verify():
    started = time.monotonic()
    c_returns = [section("CC", digit)[0] for digit in range(4)]
    assert c_returns == ["CA", "CB", "BC", "AC"]
    assert root("CC") == list(range(4))

    structural = []
    for word, return_word, expected_lengths in (
            ("B", "BCCA", [32, 32]),
            ("CA", "CBCCBCAA", [16, 16, 16, 16])):
        upper = first_return(word, 0)
        assert upper["root_orbit"] == [0, 1, 2, 3]
        assert upper["return_section"] == return_word
        children, lengths = [], []
        for cycle in cycles(root(return_word)):
            child = first_return(return_word, cycle[0])
            children.append(child)
            for final_cycle in cycles(child["section_root_permutation"]):
                lengths.append(4 * len(cycle) * len(final_cycle))
        assert sorted(lengths) == expected_lengths
        structural.append({"word": word, "first_return": upper,
                           "second_returns": children, "derived_depth3_cycles": sorted(lengths)})

    finite = []
    for digits in (1, 2, 3):
        for word in ("B", "CA"):
            cert = finite_permutation(word, digits)
            finite.append(cert)
    assert finite[0]["cycle_lengths"] == finite[1]["cycle_lengths"] == [4]
    assert finite[2]["cycle_lengths"] == finite[3]["cycle_lengths"] == [8, 8]
    assert finite[4]["cycle_lengths"] == [32, 32]
    assert finite[5]["cycle_lengths"] == [16] * 4
    for value in range(64):
        assert arithmetic_apply("CA" * 16, value, 3) == value
        assert arithmetic_apply("B" * 16, value, 3) != value
    assert arithmetic_apply("B" * 16, 0, 3) == 32
    other = [finite_permutation(word, 2) for word in ("A", "CB")]
    assert other[0]["cycle_lengths"] == [1, 1, 2, 2, 2, 2, 2, 4]
    assert other[1]["cycle_lengths"] == [1, 1, 2, 4, 4, 4]

    # The guard is on the entering parity. Equal output+section proves equality
    # on every higher tail, rather than merely on a sampled full integer.
    odd_agreement = []
    for digit in (1, 3):
        assert PERMS["B"][digit] == PERMS["C"][digit]
        assert section("B", digit) == section("C", digit)
        odd_agreement.append({"input_digit": digit, "emitted": PERMS["B"][digit],
                              "common_section": section("B", digit)[0]})
    guarded = []
    for value in (0, 1, 2, 3, 20, 21, 42, 43):
        word = "BC" if value % 2 == 0 else "CB"
        for exponent in (0, 1, 2, 5):
            result = arithmetic_apply(word * exponent, value, 3)
            assert result == arithmetic_apply("B" * (2 * exponent), value, 3)
            guarded.append({"word": word, "input": value, "exponent": exponent,
                            "digits": 3, "result": result})

    inverse_table = []
    for previous in range(4):
        state = FOLLOW[previous]
        for current in range(4):
            recovered = inverse_a_digit(previous, current)
            assert PERMS[state][recovered] == current
            inverse_table.append([previous, current, recovered])
    marked = []
    assert section("CB", 0) == ("CA", 0)
    for digits in (1, 2, 3):
        mask = 4 ** digits - 1
        assert arithmetic_apply("A", 0, digits) == 0
        for exponent in (0, 1, 2, 5):
            d = arithmetic_apply("CA" * exponent, 0, digits)
            ac = arithmetic_apply("AC" * exponent, 0, digits)
            cb = arithmetic_apply("CB" * exponent, 0, digits)
            assert ac == inverse_a_prefix(d, digits)
            assert cb == (4 * d) & mask
            marked.append({"digits": digits, "exponent": exponent,
                           "CA_zero": d, "AC_zero": ac, "CB_zero": cb})
    embedding = gamma_intertwining_certificate()
    inverse_controls = 0
    for value in range(64):
        encoded = gamma_prefix(value, 4)
        assert encoded % 2 == 0
        assert gamma_inverse_prefix(encoded, 3) == value
        inverse_controls += 1
    gamma_power_controls = []
    for exponent in (0, 1, 2, 5):
        value = arithmetic_apply("CA" * exponent, 0, 4)
        encoded = arithmetic_apply("B" * (2 * exponent), 0, 4)
        assert gamma_prefix(value, 4) == encoded
        assert gamma_inverse_prefix(encoded, 3) == value % 64
        gamma_power_controls.append({"exponent": exponent, "CA_zero_mod256": value,
                                     "B_double_exponent_zero_mod256": encoded,
                                     "recovered_CA_zero_mod64": gamma_inverse_prefix(encoded, 3),
                                     "inverse_prefix_updates": 3})
    return {"C_squared_sections": c_returns,
            "depth3_first_return_certificates": structural,
            "B_CA_prefix_permutations": finite,
            "A_CB_depth2_permutations": other,
            "CA16_is_identity_on_three_digits": True,
            "B16_has_no_three_digit_fixed_point": True, "B16_zero_mod64": 32,
            "odd_input_B_C_equalities": odd_agreement,
            "guarded_power_controls": guarded,
            "inverse_A_adjacent_digit_table": inverse_table,
            "marked_zero_query_controls": marked,
            "gamma_intertwining_bisimulation": embedding,
            "gamma_inverse_prefix_controls": inverse_controls,
            "gamma_power_readout_controls": gamma_power_controls,
            "elapsed_seconds": time.monotonic() - started}


def main():
    here = Path(__file__).resolve()
    root_path = here.parents[2]
    report = root_path / "docs/rule30/RESULTS-p3-itinerary-return-classes.md"
    result = {"schema": "rule30.p3-itinerary-return-classes.v1",
              "status": "Exact first-return obstruction and guarded query reductions; CA return remains unresolved",
              "verification": verify(),
              "source_sha256": {str(p.relative_to(root_path)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (here, report)},
              "all_ABC_single_state_power_same_depth_conjugacies_excluded": True,
              "larger_marked_families_excluded": False,
              "shrinking_index_powering_recursion_proved": False,
              "sublinear_singleton_algorithm_proved": False}
    here.with_name("p3-itinerary-return-classes.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "guarded_power_controls": 32,
                      "marked_zero_controls": 12,
                      "seconds": result["verification"]["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
