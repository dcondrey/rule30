"""Exact nonlinear normal form of balanced adjacent-defect commutators.

No group closure or singleton prefix is generated.  Small complete local
controls test the arbitrary-guard identity; directed recursive-word controls
test the all-length family proved in the accompanying report.

Run: uv run --offline --no-project python experiments/rule30/p3_balanced_defect_normal_form.py
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


def a_forward(y: int, width: int) -> int:
    return (y ^ ((y << 1) | (y << 2))) & ((1 << width) - 1)


def raw_a(y: int, width: int, inverse: bool = False) -> int:
    """Independent binary three-state Mealy action and its decoded inverse."""
    toggles = (0, 1, 1)
    successors = ((0, 2), (0, 2), (1, 2))
    state = result = 0
    for i in range(width):
        supplied = (y >> i) & 1
        if inverse:
            source = supplied ^ toggles[state]
            result |= source << i
        else:
            source = supplied
            result |= (source ^ toggles[state]) << i
        state = successors[state][source]
    return result


def raw_e(depth: int, y: int, width: int, inverse: bool = False) -> int:
    """Evaluate the unreduced group word, respecting inverse orientations.

    E_(d+1)=[A E_d A^-1,E_d], with ordinary ghg^-1h^-1 convention.
    No involution property of a recursively constructed E_d is assumed here.
    """
    if depth == 0:
        return y ^ 1

    def child(x, invert):
        return raw_e(depth - 1, x, width, invert)

    def conjugated(x, invert):
        x = raw_a(x, width, True)
        x = child(x, invert)
        return raw_a(x, width)

    if inverse:
        for action, invert in ((conjugated, True), (child, True),
                               (conjugated, False), (child, False)):
            y = action(y, invert)
    else:
        for action, invert in ((child, True), (conjugated, True),
                               (child, False), (conjugated, False)):
            y = action(y, invert)
    return y


def guard(depth: int, y: int) -> int:
    if depth < 0 or y < 0:
        raise ValueError("nonnegative depth and input required")
    if depth <= 1:
        return 1
    return canonical_guard(2 * depth, y)


def canonical_guard(position: int, y: int) -> int:
    if position < 4 or y < 0:
        raise ValueError("target position at least4 and nonnegative input required")
    low = position - 4
    # Avoid allocating a huge mask for an index much larger than the input.
    if low >= y.bit_length():
        return int(y == 0)
    return int((y & ((1 << low) - 1)) == 0 and ((y >> low) & 3) in (0, 3))


def normal_form(depth: int, y: int) -> int:
    """Whole-integer output: allocation through bit2d is charged if it flips."""
    return y ^ ((1 << (2 * depth)) if guard(depth, y) else 0)


def zero_marked(depth: int, bit: int) -> int:
    """No enormous output integer: O(log(d+2)+log(bit+2)) bit work."""
    if depth < 0 or bit < 0:
        raise ValueError("nonnegative depth and bit required")
    return int(bit == 2 * depth)


def collapsed_zero_marked(position: int, depth: int, bit: int, initial_guard) -> int:
    """General-guard zero query; charge this ONE call to initial_guard(0)."""
    if min(position, depth, bit) < 0 or depth < max(2, position // 2 + 1):
        raise ValueError("nonnegative indices and proved convergence threshold required")
    coefficient = initial_guard(0)
    if coefficient not in (0, 1):
        raise ValueError("the initial guard must be Boolean")
    return int(coefficient and bit == position + 2 * depth)


def eligible_prefixes(depth: int) -> list[int]:
    assert depth >= 2
    return [(pair << (2 * depth - 4)) | (free << (2 * depth - 2))
            for pair in (0, 3) for free in range(4)]


def raw_guarded_word(position: int, table: int, depth: int, y: int,
                     width: int, inverse: bool = False) -> int:
    """Unreduced balanced word starting with an arbitrary guarded flip."""
    if depth == 0:
        low = y & ((1 << position) - 1)
        return y ^ (((table >> low) & 1) << position)

    def child(value, invert):
        return raw_guarded_word(position, table, depth - 1, value, width, invert)

    def conjugated(value, invert):
        value = raw_a(value, width, True)
        return raw_a(child(value, invert), width)

    actions = ((conjugated, True), (child, True), (conjugated, False), (child, False)) if inverse else (
        (child, True), (conjugated, True), (child, False), (conjugated, False))
    for action, invert in actions:
        y = action(y, invert)
    return y


def iterated_guard(position: int, table: int, depth: int, y: int, width: int) -> tuple[int, int]:
    """Exact guard recurrence and separately expanded zero-wedge expression."""
    orbit = [y]
    for _ in range(depth):
        orbit.append(raw_a(orbit[-1], width, True))
    mask = (1 << position) - 1
    initial = [(table >> (value & mask)) & 1 for value in orbit]
    current = initial.copy()
    for layer in range(depth):
        coordinate = position + 2 * layer - 1
        current = [current[t] & current[t + 1] &
                   (1 ^ ((orbit[t + 1] >> coordinate) & 1) if coordinate >= 0 else 1)
                   for t in range(len(current) - 1)]
    expanded = int(all(initial))
    for layer in range(depth):
        coordinate = position + 2 * layer - 1
        for time in range(1, depth - layer + 1):
            if coordinate >= 0:
                expanded &= 1 ^ ((orbit[time] >> coordinate) & 1)
    assert len(current) == 1 and current[0] == expanded
    return current[0], expanded


def verify_general_guard_convergence() -> dict:
    records = []
    word_checks = 0
    sharp = []
    for position in range(7):
        functions = [lambda x: 0, lambda x: 1, lambda x: x.bit_count() & 1,
                     lambda x: 1 ^ (x.bit_count() & 1), lambda x: int(x == 0),
                     lambda x: x & 1, lambda x: 1 ^ (x & 1)]
        tables = sorted({sum(f(x) << x for x in range(1 << position)) for f in functions})
        threshold = max(2, position // 2 + 1)
        for depth in (threshold, threshold + 1):
            target = position + 2 * depth
            width = target + 3
            prefixes = [(pair << (target - 4)) | (free << (target - 2))
                        for pair in (0, 3) for free in range(4)]
            prefixes += [1 << i for i in range(target - 4)]
            prefixes += [1 << (target - 4), 2 << (target - 4)]
            inputs = sorted({value | high for value in prefixes
                             for high in (0, 1 << target, 1 << (target + 1))})
            for table in tables:
                for value in inputs:
                    actual, expanded = iterated_guard(position, table, depth, value, width)
                    assert actual == expanded == (table & 1) * canonical_guard(target, value)
            records.append({"initial_position": position, "depth": depth,
                            "target_position": target, "selected_guard_tables": tables,
                            "directed_inputs_per_guard": len(inputs),
                            "recurrence_and_wedge_checks": len(tables) * len(inputs)})
        if position >= 3:
            for depth in range(1, position // 2 + 1):
                target = position + 2 * depth
                width = target + 3
                value = 1
                for _ in range(depth):
                    value = raw_a(value, width)
                constant_one = (1 << (1 << position)) - 1
                actual, _ = iterated_guard(position, constant_one, depth, value, width)
                assert actual == 1 and canonical_guard(target, value) == 0 and value & 1
                sharp.append({"initial_position": position, "depth": depth,
                              "input_A_power_of_singleton": value,
                              "actual_guard": actual, "canonical_guard": 0})

    # Few complete unreduced words, distinct from the recurrence implementation.
    cases = [(0, 2, 1), (1, 2, 1), (3, 2, 0b10010110),
             (4, 3, (1 << 16) - 1), (5, 3, 1), (6, 4, 1)]
    for position, depth, table in cases:
        target = position + 2 * depth
        width = target + 3
        for value in (0, 1, 3, 3 << (target - 4), 1 << target):
            expected = value ^ (((table & 1) * canonical_guard(target, value)) << target)
            for inverse in (False, True):
                assert raw_guarded_word(position, table, depth, value, width, inverse) == expected
                word_checks += 1
    return {"scope": "All-length theorem in report; selected guards, not all Boolean functions, in these finite controls",
            "convergence_controls": records,
            "total_recurrence_and_wedge_checks": sum(row["recurrence_and_wedge_checks"] for row in records),
            "independent_unreduced_word_checks": word_checks,
            "sharpness_controls_for_p_at_least3": sharp,
            "cost_condition": "Evaluation of the supplied initial guard at zero is charged"}


def alpha(index: int, y: int, width: int) -> int:
    for _ in range(index):
        y = raw_a(y, width, True)
    y ^= 1
    for _ in range(index):
        y = raw_a(y, width)
    return y


def conjugated_e(depth: int, index: int, y: int, width: int) -> int:
    for _ in range(index):
        y = raw_a(y, width, True)
    y = raw_e(depth, y, width)
    for _ in range(index):
        y = raw_a(y, width)
    return y


def verify_guard_identity() -> dict:
    """ALL Boolean guards on0,1,2 lower bits, and complete required prefixes."""
    counts = []
    for position in range(3):
        width = position + 3
        lowmask = (1 << position) - 1
        cases = 0
        for table in range(1 << (1 << position)):
            def f(y):
                return (table >> (y & lowmask)) & 1

            def t(y):
                return y ^ (f(y) << position)

            def conjugated_t(y):
                return raw_a(t(raw_a(y, width, True)), width)

            for y in range(1 << width):
                x = raw_a(y, width, True)
                assert raw_a(x, width) == a_forward(x, width) == y
                # Ordinary gamma*T*gamma*T; both original gates are involutions.
                actual = conjugated_t(t(conjugated_t(t(y))))
                inverse_previous = (x >> (position - 1)) & 1 if position else 0
                coefficient = f(y) & f(x) & (1 ^ inverse_previous)
                expected = y ^ (coefficient << (position + 2))
                assert actual == expected
                cases += 1
        counts.append({"position": position, "all_guard_tables": 1 << (1 << position),
                       "input_prefix_width": width, "complete_cases": cases})
    # The induction step only uses these next-two-bit inverse relations.
    seam = []
    for a in range(2):
        for b in range(2):
            first_guard = int(a == b)
            inverse_guard = int(a == (a ^ b))
            assert (first_guard & inverse_guard) == int(a == b == 0)
            seam.append({"pair": [a, b], "inverse_pair": [a, a ^ b],
                         "both_equal_guards": first_guard & inverse_guard})
    return {"complete_arbitrary_guard_controls": counts,
            "total_cases": sum(row["complete_cases"] for row in counts),
            "induction_pair_seam": seam}


def verify_nonadjacent_marked_control(root: Path) -> dict:
    """Read one saved actual row; do not regenerate a singleton trajectory."""
    saved = root / "experiments/rule30/p3-dyadic-sections.json"
    row = json.loads(saved.read_text())["affine_isometric_conjugacy_falsifier"]["G8_seed"]
    assert row == 102849
    # F_i=Ad_A^i(E_2).  F_1,F_3 and their commutator fix every bit >=11.
    # The raw finite actions therefore determine the COMPLETE output after
    # reattaching the supplied high tail.  Width20 is an independent seam check.
    cone_width = 11
    mask = (1 << cone_width) - 1
    value = row & mask
    trace = [value]
    # Ordinary [F_3,F_1]=F_3 F_1 F_3^-1 F_1^-1; each F_i is involutive.
    for index in (1, 3, 1, 3):
        value = conjugated_e(2, index, value, cone_width)
        trace.append(value)
    complete = (row & ~mask) | value
    wider = row
    for index in (1, 3, 1, 3):
        wider = conjugated_e(2, index, wider, 20)
    assert wider == complete == 102465
    assert row ^ complete == (1 << 7) | (1 << 8)
    assert (row >> 8) & 1 == 1 and (complete >> 8) & 1 == 0
    adjacent = []
    for index in range(4):
        after = conjugated_e(3, index, row, 20)
        assert after == row
        adjacent.append({"index": index, "output": after})
    return {"saved_row_path": str(saved.relative_to(root)),
            "saved_row_key": "affine_isometric_conjugacy_falsifier.G8_seed",
            "actual_time": 8, "actual_row": row,
            "ordinary_commutator": "[Ad_A^3(E_2),Ad_A(E_2)]",
            "complete_dependency_cone_bits": cone_width,
            "low_cone_intermediate_values": trace,
            "complete_output": complete, "changed_bits": [7, 8],
            "marked_bit": 8, "marked_before": 1, "marked_after": 0,
            "adjacent_controls": adjacent,
            "new_singleton_updates": 0}


def verify_parity_collection() -> dict:
    """Exact six-swap collection, with an independent raw-Mealy evaluator."""
    word = list(range(8))
    corrections = []
    for even in (2, 4, 6):
        position = word.index(even)
        while word[position - 1] % 2:
            left, right = word[position - 1:position + 1]
            corrections.append({"prefix": word[:position - 1], "left": left, "right": right})
            word[position - 1:position + 1] = [right, left]
            position -= 1
    assert word == [0, 2, 4, 6, 1, 3, 5, 7] and len(corrections) == 6

    def act(indices, value, width, inverse=False):
        for index in indices if inverse else reversed(indices):
            value = alpha(index, value, width)
        return value

    def correction(record, value, width):
        prefix = record["prefix"]
        value = act(prefix, value, width, inverse=True)
        # [alpha_left,alpha_right], ordinary composition.
        for index in (record["right"], record["left"], record["right"], record["left"]):
            value = alpha(index, value, width)
        return act(prefix, value, width)

    def collected(value, width, omit=None):
        value = act(word, value, width)
        for number in reversed(range(6)):
            if number != omit:
                value = correction(corrections[number], value, width)
        return value

    for value in (0, 1, 3, 7, 0xaaaa, 1 << 19):
        assert collected(value, 22) == act(list(range(8)), value, 22)
    complete = collected(0, 15)
    assert complete == collected(0, 22) == 25712
    # B0=tau0*A, with actual zero initial input.  This is a single bounded
    # method control, not a Rule30 singleton-prefix regeneration.
    direct_b = 0
    for _ in range(8):
        direct_b = raw_a(direct_b, 22) ^ 1
    assert direct_b == complete

    def itinerary_h(value):
        return raw_a(value, max(3, value.bit_length() + 2)) >> 2

    def marked_values(value):
        orbit = [value]
        for _ in range(6):
            orbit.append(itinerary_h(orbit[-1]))
        return {"index13": (orbit[5] >> 1) & 1,
                "index14": orbit[6] & 1, "H_prefix": orbit}

    complete_marked = marked_values(complete)
    assert complete_marked["index13"] == 1 and complete_marked["index14"] == 0
    omissions = []
    for omitted in range(6):
        altered = collected(0, 15, omit=omitted)
        assert altered == collected(0, 22, omit=omitted)
        omissions.append({"omitted_correction": omitted + 1,
                          "complete_modified_output": altered,
                          **marked_values(altered)})
    assert omissions[2]["complete_modified_output"] == 25676
    assert omissions[4]["complete_modified_output"] == 26540
    assert omissions[5]["complete_modified_output"] == 28428
    assert omissions[2]["index14"] == 0
    assert omissions[4]["index14"] == omissions[5]["index14"] == 1
    assert all(omissions[i]["index13"] == 1 for i in (2, 4, 5))
    assert omissions[3]["index13"] == 0
    erasure = [x ^ y for x, y in zip(complete_marked["H_prefix"], omissions[2]["H_prefix"])]
    assert erasure == [60, 25, 15, 12, 1, 0, 0]
    return {"ordinary_original_word": list(range(8)), "ordinary_shuffled_word": word,
            "corrections_in_ordinary_product_order": corrections,
            "all_input_identity_directed_controls": 6,
            "complete_action_cone_bits": 15,
            "actual_B0_power": 8, "actual_B0_zero_image": complete,
            "actual_marked_queries": complete_marked,
            "single_correction_omissions": omissions,
            "C3_difference_history": erasure,
            "scope": "All corrections retained except the one identified; altered values are not asserted singleton trajectories"}


def verify() -> dict:
    local = verify_guard_identity()
    convergence = verify_general_guard_convergence()
    family_controls = []
    for depth in range(5):
        position = 2 * depth
        width = position + 5
        if depth <= 1:
            prefixes = list(range(8))
        else:
            prefixes = eligible_prefixes(depth)
            assert len(set(prefixes)) == 8 and all(guard(depth, x) for x in prefixes)
            prefixes += [1 << i for i in range(position - 4)]
            prefixes += [(pair << (position - 4)) | (free << (position - 2))
                         for pair in (1, 2) for free in range(4)]
        inputs = sorted({x ^ target ^ high for x in prefixes
                         for target in (0, 1 << position)
                         for high in (0, 1 << (position + 3))})
        for y in inputs:
            claimed = normal_form(depth, y)
            assert raw_e(depth, y, width) == claimed
            assert raw_e(depth, y, width, True) == claimed
            assert normal_form(depth, claimed) == y
            assert (claimed ^ y) in (0, 1 << position)
        family_controls.append({"depth": depth, "flipped_bit": position,
                                "directed_inputs": len(inputs),
                                "forward_and_inverse_word_checks": 2 * len(inputs),
                                "eligible_prefixes": eligible_prefixes(depth) if depth >= 2 else None,
                                "unreduced_primitive_word_length": (7 * 4 ** depth - 4) // 3})

    adjacent_controls = 0
    for index in (0, 1, 3):
        width = 2 * index + 9
        for y in (0, 1, 3, 4, 19, (1 << (width - 1)) | 9):
            actual = alpha(index + 1, alpha(index, alpha(index + 1,
                           alpha(index, y, width), width), width), width)
            expected = conjugated_e(1, index, y, width)
            assert actual == expected
            adjacent_controls += 1

    cylinder_controls = 0
    singleton_controls = []
    for depth in range(4):
        for index in range(3):
            width = 2 * depth + 2 * index + 8
            for x in (0, 1, 5):
                actual = conjugated_e(depth, index, x << (2 * depth), width)
                expected = alpha(index, x, width - 2 * depth) << (2 * depth)
                assert actual == expected
                cylinder_controls += 1
            row = 1
            for _ in range(index):
                row = a_forward(row, width)
            actual_zero = conjugated_e(depth, index, 0, width)
            assert actual_zero == row << (2 * depth)
            singleton_controls.append({"depth": depth, "index": index,
                                       "zero_image": actual_zero,
                                       "marked_bit": index + 2 * depth,
                                       "equals_original_singleton_center": (row >> index) & 1})

    huge_depth = 10 ** 1000
    assert zero_marked(huge_depth, 2 * huge_depth) == 1
    assert zero_marked(huge_depth, 2 * huge_depth - 1) == 0
    assert zero_marked(huge_depth, 2 * huge_depth + 1) == 0
    assert guard(huge_depth, 0) == 1 and guard(huge_depth, 1) == 0
    huge_position = 10 ** 500
    convergence_depth = huge_position // 2 + 1
    target = huge_position + 2 * convergence_depth
    calls = []
    def supplied_guard(value):
        calls.append(value)
        return 1
    assert collapsed_zero_marked(huge_position, convergence_depth, target, supplied_guard) == 1
    assert collapsed_zero_marked(huge_position, convergence_depth, target - 1, supplied_guard) == 0
    assert calls == [0, 0]
    assert collapsed_zero_marked(huge_position, convergence_depth, target, lambda _: 0) == 0
    root = Path(__file__).resolve().parents[2]
    nonadjacent = verify_nonadjacent_marked_control(root)
    collection = verify_parity_collection()
    paths = [Path(__file__).resolve(), root / "docs/rule30/RESULTS-p3-balanced-defect-normal-form.md",
             root / "docs/rule30/RESULTS-p3-defect-derived-series.md",
             root / "experiments/rule30/p3-dyadic-sections.json",
             root / "experiments/rule30/p3_dyadic_norm_collection.py"]
    return {"status": "PASS", "scope": "Exact nonlinear simplification of a balanced commutator family; no B-norm query bound",
            "all_length_proof_location": "RESULTS-p3-balanced-defect-normal-form.md, sections1-3",
            "local": local, "normal_form_word_controls": family_controls,
            "arbitrary_initial_guard_convergence": convergence,
            "adjacent_norm_interchange_controls": adjacent_controls,
            "zero_cylinder_controls": cylinder_controls,
            "directed_shifted_singleton_controls": singleton_controls,
            "actual_nonadjacent_marked_control": nonadjacent,
            "actual_norm_parity_collection": collection,
            "large_binary_index_control": {"depth_bit_length": huge_depth.bit_length(),
                                            "three_marked_queries": "PASS",
                                            "general_initial_position_bit_length": huge_position.bit_length(),
                                            "general_guard_calls_per_query": 1,
                                            "large_output_integer_or_mask_constructed": False},
            "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}


if __name__ == "__main__":
    result = verify()
    output = Path(__file__).with_name("p3-balanced-defect-normal-form.json")
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "output": str(output),
                      "complete_guard_cases": result["local"]["total_cases"],
                      "normal_form_word_checks": sum(r["forward_and_inverse_word_checks"]
                                                    for r in result["normal_form_word_controls"]),
                      "cylinder_controls": result["zero_cylinder_controls"]}))
