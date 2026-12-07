"""Paid prefix regeneration and exact actual-orbit obstruction witnesses.

No global fixed-rate inequality or sublinear center-query algorithm is claimed.
Prefix routines retain current rows; the trace routine retains compressed words.
Verification separately reconstructs physical C prefixes and Newton coefficients.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


PERM = ((0, 3, 2, 1), (1, 2, 3, 0), (3, 2, 1, 0))
FOLLOW = (0, 1, 2, 2)


def digits(value: int, length: int) -> list[int]:
    return [(value >> (2 * index)) & 3 for index in range(length)]


def packed(word: list[int]) -> int:
    return sum(digit << (2 * index) for index, digit in enumerate(word))


def k_step(word: list[int]) -> list[int]:
    state, output = 2, []
    for digit in word:
        emitted = PERM[state][digit]
        output.append(emitted)
        state = FOLLOW[emitted]
    return output


def regenerate(prefix: list[int], k: int, initial: int = 0) -> dict:
    if not isinstance(k, int) or k < 1 or len(prefix) != 2 * k:
        raise ValueError("Expected k>=1 and exactly 2k input digits")
    if any(not isinstance(digit, int) or digit not in range(4) for digit in prefix):
        raise ValueError("Expected base-four input digits")
    if not isinstance(initial, int) or not 0 <= initial < 1 << (4 * k):
        raise ValueError("Initial residue is outside the requested prefix")
    fine_initial, coarse_initial = digits(initial, 2 * k), digits(initial, k)
    fine, coarse = fine_initial.copy(), coarse_initial.copy()
    time, match, output = 0, None, None
    while True:
        if time % 2 == 0 and fine == prefix:
            assert match is None
            match, output = time // 2, coarse.copy()
        fine = k_step(fine)
        time += 1
        if time % 2 == 0:
            coarse = k_step(coarse)
        if fine == fine_initial:
            break
        assert time < 1 << (4 * k)
    assert time % 2 == 0
    result = {"k": k, "fine_period": time,
              "fine_digit_transitions": 2 * k * time,
              "coarse_digit_transitions": k * (time // 2),
              "retained_period_tables": 0,
              "even_orbit_input_index": match}
    if coarse != coarse_initial:
        result.update({"status": "rate_failure", "collision_L": [0, time // 2],
                       "collision_target_prefixes": [coarse_initial, coarse]})
    elif output is None:
        result["status"] = "outside_even_orbit"
    else:
        result.update({"status": "decoded", "output": output})
    return result


def reconstruct_query(prefix: list[int], k: int, branch: int, digit_index: int) -> dict:
    if not isinstance(k, int) or k < 1 or len(prefix) != k:
        raise ValueError("Expected k>=1 and exactly k coarse digits")
    if any(not isinstance(digit, int) or digit not in range(4) for digit in prefix):
        raise ValueError("Expected base-four input digits")
    if not isinstance(branch, int) or not 0 <= branch < 1 << (4 * k):
        raise ValueError("Branch is outside the finite orbit bound")
    if not isinstance(digit_index, int) or not 0 <= digit_index < 2 * k:
        raise ValueError("Selected digit is outside the fine prefix")
    fine, coarse = [0] * (2 * k), [0] * k
    time, coarse_period, matches, selected = 0, None, 0, None
    coarse_index, selected_index = None, None
    while True:
        if time % 2 == 0 and coarse == prefix:
            if coarse_index is None:
                coarse_index = time // 2
            if matches == branch:
                selected, selected_index = fine[digit_index], time // 2
            matches += 1
        fine = k_step(fine)
        time += 1
        if time % 2 == 0:
            coarse = k_step(coarse)
            if coarse_period is None and not any(coarse):
                coarse_period = time // 2
        if not any(fine):
            break
        assert time < 1 << (4 * k)
    result = {"k": k, "fine_period": time, "coarse_period": coarse_period,
              "fine_digit_transitions": 2 * k * time,
              "coarse_digit_transitions": k * (time // 2),
              "retained_period_tables": 0, "digit_index": digit_index}
    if any(coarse):
        result["status"] = "rate_failure"
    else:
        assert coarse_period is not None and time % (2 * coarse_period) == 0
        fibers = time // (2 * coarse_period)
        assert matches in (0, fibers)
        result.update({"fiber_size": fibers, "required_branch_bits": fibers.bit_length() - 1,
                       "coarse_orbit_index": coarse_index})
        if not matches:
            result["status"] = "outside_coarse_orbit"
        elif branch >= fibers:
            result["status"] = "branch_out_of_range"
        else:
            assert selected is not None and selected_index == coarse_index + branch * coarse_period
            result.update({"status": "reconstructed", "digit": selected,
                           "even_orbit_input_index": selected_index})
    return result


def c_step_scalar(value: int, width: int) -> int:
    bits = [(value >> index) & 1 for index in range(width)]
    following = [bits[0] ^ 1, bits[1] ^ 1]
    for index in range(2, width):
        neighborhood = 4 * bits[index] + 2 * bits[index - 1] + bits[index - 2]
        following.append((30 >> neighborhood) & 1)
    return sum(bit << index for index, bit in enumerate(following))


def c_step_packed(value: int) -> int:
    return value ^ ((value << 1) | (value << 2)) ^ (3 - 2 * (value & 1))


def test_return_gate(k: int, initial: int = 0) -> dict:
    if not isinstance(k, int) or k < 1:
        raise ValueError("Expected k>=1")
    if not isinstance(initial, int) or not 0 <= initial < 1 << (4 * k):
        raise ValueError("Physical seed is outside the fine prefix")
    row, time = initial, 0
    coarse_mask = (1 << (2 * k)) - 1
    while True:
        row = c_step_scalar(row, 4 * k)
        time += 1
        if (row ^ initial) & coarse_mask == 0:
            break
        assert time < 1 << (2 * k)
    difference = row ^ initial
    depth = ((difference & -difference).bit_length() - 1) // 2 if difference else None
    assert depth is None or k <= depth < 2 * k
    return {"k": k, "coarse_period": time, "rate_condition_holds": bool(difference),
            "first_nonfixed_depth": depth, "physical_prefix_at_return": row,
            "physical_cell_transitions": 4 * k * time, "retained_period_tables": 0}


def phi_scalar(value: int, length: int) -> int:
    bits = [(value >> index) & 1 for index in range(2 * length)]
    result = 0
    for time in range(length):
        result |= (bits[0] + 2 * bits[1]) << (2 * time)
        bits = [(30 >> (4 * bits[index + 2] + 2 * bits[index + 1] + bits[index])) & 1
                for index in range(len(bits) - 2)]
    return result


def physical_row(n: int, initial: int = 0) -> set[int]:
    live = {0} | {-1 - site for site in range(initial.bit_length()) if (initial >> site) & 1}
    for time in range(n):
        following = set()
        for site in range(min(live) - 1, max(live) + 2):
            code = 4 * int(site - 1 in live) + 2 * int(site in live) + int(site + 1 in live)
            if (30 >> code) & 1:
                following.add(site)
        live = following
    return live


def independent_orbit(initial: int, length: int) -> list[int]:
    physical, values = initial, []
    encoded_initial = phi_scalar(initial, length)
    width = 2 * length
    while True:
        encoded = phi_scalar(physical, length)
        if values and encoded == encoded_initial:
            return values
        values.append(encoded)
        physical = c_step_scalar(physical, width)
        assert len(values) <= 1 << width


def check_regeneration() -> dict:
    certificates, total_transitions = [], 0
    for k in range(1, 7):
        fine_orbit = independent_orbit(0, 2 * k)
        coarse_orbit = independent_orbit(0, k)
        period = len(fine_orbit)
        indices = range(period // 2) if k <= 3 else sorted({0, 1, 3, period // 2 - 1})
        cases = 0
        for index in indices:
            prefix = digits(fine_orbit[2 * index], 2 * k)
            result = regenerate(prefix, k)
            assert result["status"] == "decoded"
            assert result["fine_period"] == period
            assert result["even_orbit_input_index"] == index
            assert packed(result["output"]) == coarse_orbit[index % len(coarse_orbit)]
            assert result["fine_digit_transitions"] + result["coarse_digit_transitions"] == 5 * k * period // 2
            total_transitions += result["fine_digit_transitions"] + result["coarse_digit_transitions"]
            cases += 1
        certificates.append({"k": k, "fine_period": period, "coarse_period": len(coarse_orbit),
                             "decoded_prefix_cases": cases})
    outside = regenerate([1, 0], 1)
    assert outside["status"] == "outside_even_orbit"
    initial = phi_scalar(2, 2)
    failure = regenerate(digits(initial, 2), 1, initial)
    assert initial == 14 and failure["status"] == "rate_failure"
    assert failure["fine_period"] == 2 and failure["collision_target_prefixes"] == [[2], [1]]
    assert c_step_packed(2) == 13 and c_step_packed(13) == 50
    return {"actual_zero_orbit_certificates": certificates,
            "charged_decoder_digit_transitions": total_transitions,
            "outside_even_orbit_control": outside,
            "physical_seed2_uniform_rate_counterexample": failure}


def check_reconstruction() -> dict:
    certificates, ambiguity, cases, transitions = [], [], 0, 0
    for k in range(1, 7):
        fine_orbit = independent_orbit(0, 2 * k)
        coarse_orbit = independent_orbit(0, k)
        fibers = len(fine_orbit) // (2 * len(coarse_orbit))
        indices = range(len(fine_orbit) // 2) if k <= 3 else sorted({0, 1, 3, len(fine_orbit) // 2 - 1})
        depth_cases = 0
        for index in indices:
            coarse_index = index % len(coarse_orbit)
            branch = index // len(coarse_orbit)
            prefix = digits(coarse_orbit[coarse_index], k)
            for digit_index in sorted({0, 2 * k - 1}):
                result = reconstruct_query(prefix, k, branch, digit_index)
                assert result["status"] == "reconstructed" and result["fiber_size"] == fibers
                assert result["coarse_period"] == len(coarse_orbit)
                assert result["fine_period"] == len(fine_orbit)
                assert result["even_orbit_input_index"] == index
                assert result["digit"] == (fine_orbit[2 * index] >> (2 * digit_index)) & 3
                transitions += result["fine_digit_transitions"] + result["coarse_digit_transitions"]
                cases += 1
                depth_cases += 1
        certificates.append({"k": k, "fiber_size": fibers,
                             "required_branch_bits": fibers.bit_length() - 1,
                             "selected_digit_cases": depth_cases})
        if k == 1:
            for branch in range(fibers):
                ambiguity.append(reconstruct_query([0], k, branch, 1))
    assert [case["digit"] for case in ambiguity] == [0, 2]
    outside = reconstruct_query([1], 1, 0, 0)
    invalid_branches = [reconstruct_query([0], 1, branch, 0) for branch in (2, 3)]
    assert outside["status"] == "outside_coarse_orbit"
    assert all(result["status"] == "branch_out_of_range" for result in invalid_branches)
    rejected_positions = []
    for digit_index in (-1, 2, 3):
        try:
            reconstruct_query([0], 1, 0, digit_index)
        except ValueError:
            rejected_positions.append(digit_index)
        else:
            raise AssertionError("Out-of-prefix selected digit was accepted")
    return {"certificates": certificates, "selected_digit_cases": cases,
            "charged_digit_transitions": transitions, "actual_inverse_ambiguity": ambiguity,
            "outside_coarse_orbit_control": outside, "invalid_branch_controls": invalid_branches,
            "rejected_selected_positions": rejected_positions}


def check_return_gates() -> dict:
    certificates = []
    for k in range(1, 7):
        gate = test_return_gate(k)
        coarse_period = len(independent_orbit(0, k))
        fine_period = len(independent_orbit(0, 2 * k))
        assert gate["coarse_period"] == coarse_period
        assert gate["rate_condition_holds"] == (fine_period > coarse_period)
        depth, row, drivers = gate["first_nonfixed_depth"], 0, []
        assert depth is not None
        for _ in range(coarse_period):
            drivers.append(((row >> (2 * depth - 1)) & 1, (row >> (2 * depth - 2)) & 1))
            row = c_step_packed(row)
        A, B, E = summary(drivers)
        assert A or E
        assert (row >> (2 * depth)) & 3 == A + 2 * E
        gate.update({"fine_period": fine_period, "nonfixed_actual_return_summary": [A, B, E]})
        certificates.append(gate)
    seed, row, power_returns = 372, 372, []
    for time in range(1, 33):
        row = c_step_packed(row)
        if time in (16, 32):
            physical = physical_row(time, seed)
            reconstructed = sum(1 << (time - 1 - site) for site in physical if site < time)
            assert max(physical) == time and reconstructed == row
            difference = row ^ seed
            power_returns.append({"time": time, "complete_physical_C_row": row,
                                  "v2_difference": (difference & -difference).bit_length() - 1})
    assert [item["v2_difference"] for item in power_returns] == [6, 16]
    gate = test_return_gate(4, seed)
    assert not gate["rate_condition_holds"] and gate["coarse_period"] == 32
    assert len(independent_orbit(seed, 4)) == len(independent_orbit(seed, 8)) == 32
    itinerary = phi_scalar(seed, 8)
    failure = regenerate(digits(itinerary, 8), 4, itinerary)
    assert failure["status"] == "rate_failure" and failure["collision_L"] == [0, 16]
    assert failure["collision_target_prefixes"][1] == digits(
        phi_scalar(power_returns[0]["complete_physical_C_row"], 4), 4)
    return {"actual_zero_orbit_certificates": certificates,
            "restricted_root_counterexample": {"physical_seed": seed, "low_two_bits": [0, 0],
                                               "power_returns": power_returns, "gate": gate,
                                               "itinerary_8": itinerary, "decoder_collision": failure}}


def or_product(first: set[int], second: set[int]) -> set[int]:
    result = set()
    for a in first:
        for b in second:
            result.symmetric_difference_update({a | b})
    return result


def check_newton_bridge() -> dict:
    supports = [{1}, {1}]
    for _ in range(2, 15):
        lower, upper = supports[-2:]
        supports.append({index + 1 for index in lower ^ upper ^ or_product(lower, upper)})
    rows, row = [], 0
    width, time_count = 16, 128
    for _ in range(time_count):
        rows.append(row)
        following = c_step_scalar(row, width)
        assert following == c_step_packed(row) & ((1 << width) - 1)
        row = following
    for site, support in enumerate(supports):
        differences = [(row >> site) & 1 for row in rows]
        actual = set()
        for index in range(time_count):
            if differences[0]:
                actual.add(index)
            differences = [a ^ b for a, b in zip(differences, differences[1:])]
        assert actual == support
        for time, row in enumerate(rows):
            evaluated = sum(index & time == index for index in support) % 2
            assert evaluated == ((row >> site) & 1)
    degrees = [max(support) for support in supports]
    assert degrees == [1, 1, 2, 4, 7, 8, 16, 25, 32, 58, 63, 63, 63, 63, 64]
    assert (degrees[10], degrees[11]) == (degrees[12], degrees[13]) == (63, 63)
    assert degrees[12] == 63 and degrees[14] == 64
    crossings = {}
    for exponent in range(7):
        crossing = next(site for site, support in enumerate(supports) if max(support) >= 1 << exponent)
        actual = next(site for site in range(width) if (rows[1 << exponent] >> site) & 1)
        assert crossing == actual
        crossings[exponent] = crossing
    return {"newton_coefficients_from_independent_physical_differences": len(supports) * time_count,
            "physical_newton_evaluations": len(supports) * time_count,
            "verified_coefficient_range": [0, time_count - 1],
            "exact_newton_supports": [sorted(support) for support in supports],
            "physical_C_prefix_width": width, "physical_C_prefix_rows": rows,
            "degree_sequence": degrees, "power_time_first_nonzero_bit": crossings,
            "leading_degree_pair_collision": [{"pair_sites": [10, 11], "next_degree": 63},
                                              {"pair_sites": [12, 13], "next_degree": 64}]}


def check_singleton_connection() -> int:
    row = 0
    for time in range(1, 25):
        row = c_step_packed(row)
        physical = physical_row(time)
        assert max(physical) == time
        reconstructed = sum(1 << (time - 1 - site) for site in physical if site < time)
        assert row == reconstructed
        assert row.bit_length() == 2 * time
        assert ((row >> (time - 1)) & 1) == int(0 in physical)
    return 24


def compose(first: tuple[int, int, int], second: tuple[int, int, int]) -> tuple[int, int, int]:
    a, b, c = first
    d, e, f = second
    return a ^ d, b ^ e, c ^ f ^ (e * a)


def summary(driver: list[tuple[int, int]]) -> tuple[int, int, int]:
    result = (0, 0, 0)
    for c, d in driver:
        result = compose(result, (c | d, 1 ^ c, c))
    return result


def pair_step(a: int, b: int, c: int, d: int) -> tuple[int, int]:
    return a ^ (c | d), b ^ (a | c)


class TraceGrammar:
    def __init__(self) -> None:
        self.nodes = [(0, None, None, (0, 0, 0), 0)]
        self.nodes.extend((1, None, None, action, 0)
                          for action in ((0, 1, 0), (1, 1, 0), (1, 0, 1)))
        self.concatenations: dict[tuple[int, int], int] = {}
        self.transductions: dict[tuple[int, int], int] = {}
        self.post_transductions: dict[tuple[int, int], int] = {}
        self.concat_requests = 0

    def action(self, root: int, entry: int) -> int:
        A, B, E = self.nodes[root][3]
        a, b = entry & 1, entry >> 1
        return (a ^ A) + 2 * (b ^ (B * a) ^ E)

    def concatenate(self, left: int, right: int) -> int:
        self.concat_requests += 1
        if not left:
            return right
        if not right:
            return left
        key = left, right
        if key not in self.concatenations:
            root = len(self.nodes)
            self.concatenations[key] = root
            first, second = self.nodes[left], self.nodes[right]
            self.nodes.append((first[0] + second[0], left, right,
                               compose(first[3], second[3]), 1 + max(first[4], second[4])))
            assert left < root and right < root
        return self.concatenations[key]

    def join(self, roots: list[int]) -> int:
        if not roots:
            return 0
        while len(roots) > 1:
            roots = [self.concatenate(roots[index], roots[index + 1])
                     if index + 1 < len(roots) else roots[index]
                     for index in range(0, len(roots), 2)]
        return roots[0]

    def from_symbols(self, symbols: list[int]) -> int:
        if any(not isinstance(symbol, int) or symbol not in range(3) for symbol in symbols):
            raise ValueError("Expected three-letter driver classes")
        return self.join([symbol + 1 for symbol in symbols])

    def expand(self, root: int) -> list[int]:
        output, pending = [], [root]
        while pending:
            node = pending.pop()
            if not node:
                continue
            _, left, right, _, _ = self.nodes[node]
            if left is None:
                output.append(node - 1)
            else:
                pending.extend((right, left))
        return output

    def slice(self, root: int, start: int, length: int) -> int:
        if not isinstance(start, int) or not isinstance(length, int) or not (
                0 <= start <= self.nodes[root][0] and 0 <= length <= self.nodes[root][0] - start):
            raise ValueError("Slice is outside the represented history")
        pieces, pending = [], [(root, start, length)]
        while pending:
            node, offset, count = pending.pop()
            if not count:
                continue
            if offset == 0 and count == self.nodes[node][0]:
                pieces.append(node)
                continue
            _, left, right, _, _ = self.nodes[node]
            assert left is not None
            left_count = self.nodes[left][0]
            if offset >= left_count:
                pending.append((right, offset - left_count, count))
            else:
                taken = min(count, left_count - offset)
                pending.append((right, 0, count - taken))
                pending.append((left, offset, taken))
        return self.join(pieces)

    def repeat(self, root: int, copies: int) -> int:
        if not isinstance(copies, int) or copies < 0:
            raise ValueError("Expected a nonnegative repetition count")
        powers = []
        while copies:
            if copies & 1:
                powers.append(root)
            copies >>= 1
            if copies:
                root = self.concatenate(root, root)
        return self.join(powers)

    def periodic_interval(self, root: int, start: int, length: int) -> int:
        if not self.nodes[root][0]:
            raise ValueError("Expected a nonempty source period")
        if not isinstance(start, int) or not isinstance(length, int) or start < 0 or length < 0:
            raise ValueError("Expected nonnegative interval coordinates")
        period, pieces = self.nodes[root][0], []
        phase = start % period
        if phase:
            taken = min(length, period - phase)
            pieces.append(self.slice(root, phase, taken))
            length -= taken
        copies, remainder = divmod(length, period)
        pieces.extend((self.repeat(root, copies), self.slice(root, 0, remainder)))
        return self.join(pieces)

    def symbol_at(self, root: int, index: int) -> int:
        if not isinstance(index, int) or not 0 <= index < self.nodes[root][0]:
            raise ValueError("Selected letter is outside the represented history")
        while self.nodes[root][1] is not None:
            _, left, right, _, _ = self.nodes[root]
            left_length = self.nodes[left][0]
            if index < left_length:
                root = left
            else:
                index -= left_length
                root = right
        return root - 1

    def reachable_count(self, root: int) -> int:
        seen, pending = set(), [root]
        while pending:
            node = pending.pop()
            if node in seen:
                continue
            seen.add(node)
            _, left, right, _, _ = self.nodes[node]
            if left is not None:
                pending.extend((left, right))
        return len(seen)

    def transduce(self, root: int, entry: int) -> int:
        if not isinstance(entry, int) or entry not in range(4):
            raise ValueError("Expected a two-bit parent entry state")
        pending = [(root, entry)]
        while pending:
            node, state = pending[-1]
            key = node, state
            if key in self.transductions:
                pending.pop()
                continue
            _, left, right, _, _ = self.nodes[node]
            if left is None:
                self.transductions[key] = min(state, 2) + 1 if node else 0
                pending.pop()
                continue
            first = left, state
            if first not in self.transductions:
                pending.append(first)
                continue
            second = right, self.action(left, state)
            if second not in self.transductions:
                pending.append(second)
                continue
            self.transductions[key] = self.concatenate(
                self.transductions[first], self.transductions[second])
            pending.pop()
        return self.transductions[root, entry]

    def prefix_state(self, root: int, length: int, entry: int = 0) -> int:
        if not isinstance(length, int) or not 0 <= length <= self.nodes[root][0]:
            raise ValueError("Requested prefix is outside the represented history")
        if not isinstance(entry, int) or entry not in range(4):
            raise ValueError("Expected a two-bit parent entry state")
        if length == self.nodes[root][0]:
            return self.action(root, entry)
        while length:
            _, left, right, _, _ = self.nodes[root]
            assert left is not None
            left_length = self.nodes[left][0]
            if length < left_length:
                root = left
            else:
                entry = self.action(left, entry)
                length -= left_length
                root = right
        return entry

    def post_transduce(self, root: int, entry: int) -> int:
        if not isinstance(entry, int) or entry not in range(4):
            raise ValueError("Expected a two-bit parent entry state")
        pending = [(root, entry)]
        while pending:
            node, state = pending[-1]
            key = node, state
            if key in self.post_transductions:
                pending.pop()
                continue
            _, left, right, _, _ = self.nodes[node]
            if left is None:
                self.post_transductions[key] = min(self.action(node, state), 2) + 1 if node else 0
                pending.pop()
                continue
            first = left, state
            if first not in self.post_transductions:
                pending.append(first)
                continue
            second = right, self.action(left, state)
            if second not in self.post_transductions:
                pending.append(second)
                continue
            self.post_transductions[key] = self.concatenate(
                self.post_transductions[first], self.post_transductions[second])
            pending.pop()
        return self.post_transductions[root, entry]


def regenerate_trace_prefixes(depth: int) -> tuple[TraceGrammar, list[dict]]:
    if not isinstance(depth, int) or depth < 1:
        raise ValueError("Expected positive actual prefix depth")
    grammar = TraceGrammar()
    root, records = grammar.from_symbols([0, 2]), []
    for current in range(1, depth + 1):
        length, _, _, action, height = grammar.nodes[root]
        reachable = grammar.reachable_count(root)
        record = {"depth": current, "period": length, "root": root,
                  "driver_summary": action, "reachable_rules": reachable,
                  "height": height, "retained_rules": len(grammar.nodes),
                  "retained_transductions": len(grammar.transductions)}
        assert height <= 2 * current - 1
        records.append(record)
        if current == depth:
            break
        pieces, state = [], 0
        prior_rules, prior_transductions = len(grammar.nodes), len(grammar.transductions)
        for factor in range(1, 5):
            pieces.append(grammar.transduce(root, state))
            state = grammar.action(root, state)
            if not state:
                break
        assert not state and factor in (1, 2, 4)
        root = grammar.join(pieces)
        record.update({"following_factor": factor,
                       "new_rules_for_extension": len(grammar.nodes) - prior_rules,
                       "new_transductions_for_extension": len(grammar.transductions) - prior_transductions})
        assert record["new_rules_for_extension"] <= 4 * reachable + 3
        assert record["new_transductions_for_extension"] <= 4 * reachable
        assert grammar.nodes[root][0] == factor * length
    return grammar, records


def grammar_return_gate(grammar: TraceGrammar, records: list[dict], k: int) -> dict:
    if not isinstance(k, int) or not 1 <= k <= len(records):
        raise ValueError("Gate depth is outside the regenerated source prefixes")
    root = records[k - 1]["root"]
    source_rules, initial_rules = 0, len(grammar.nodes)
    for depth in range(k, 2 * k):
        source_rules += grammar.reachable_count(root)
        state = grammar.action(root, 0)
        if state:
            return {"k": k, "coarse_period": records[k - 1]["period"],
                    "rate_condition_holds": True, "first_nonfixed_depth": depth,
                    "nonfixed_pair": state, "driver_root": root,
                    "nonfixed_return_summary": grammar.nodes[root][3],
                    "source_rule_visits_bound": source_rules,
                    "new_rules": len(grammar.nodes) - initial_rules}
        root = grammar.transduce(root, 0)
    return {"k": k, "coarse_period": records[k - 1]["period"],
            "rate_condition_holds": False, "first_nonfixed_depth": None,
            "source_rule_visits_bound": source_rules,
            "new_rules": len(grammar.nodes) - initial_rules}


def read_trace_pair(grammar: TraceGrammar, records: list[dict], depth: int, time: int) -> int:
    if not isinstance(depth, int) or not 1 <= depth <= len(records):
        raise ValueError("Selected pair is outside the regenerated source prefixes")
    if not isinstance(time, int) or time < 0:
        raise ValueError("Expected a nonnegative binary clock")
    if depth == 1:
        return 3 * (time % 2)
    driver = records[depth - 2]
    factor = records[depth - 1]["period"] // driver["period"]
    entry = 0
    for _ in range((time // driver["period"]) % factor):
        entry = grammar.action(driver["root"], entry)
    return grammar.prefix_state(driver["root"], time % driver["period"], entry)


def onset_step(grammar: TraceGrammar, root: int) -> int:
    length = grammar.nodes[root][0]
    if not length or grammar.symbol_at(root, 0) != 2:
        raise ValueError("Expected a nonempty onset-normalized actual driver")
    output = grammar.transduce(grammar.slice(root, 1, length - 1), 3)
    assert grammar.nodes[output][0] == length - 1
    assert not output or grammar.symbol_at(output, 0) == 2
    return output


def trace_operator_power(grammar: TraceGrammar, root: int, exponent: int, step) -> tuple[int, dict]:
    results, pending = {}, [(root, exponent)]
    requests, steps, peak, source_rules, source_heights = 1, 0, 1, 0, 0
    while pending:
        node, count = pending[-1]
        key = node, count
        if key in results:
            pending.pop()
            continue
        if not count:
            results[key] = node
            pending.pop()
            continue
        if count == 1:
            source_rules += grammar.reachable_count(node)
            source_heights += grammar.nodes[node][4]
            results[key] = step(grammar, node)
            steps += 1
            pending.pop()
            continue
        half = count // 2
        first = node, half
        if first not in results:
            pending.append(first)
            requests += 1
            peak = max(peak, len(pending))
            continue
        second = results[first], count - half
        if second not in results:
            pending.append(second)
            requests += 1
            peak = max(peak, len(pending))
            continue
        results[key] = results[second]
        pending.pop()
    return results[root, exponent], {"atomic_layer_steps": steps,
                                    "composition_requests": requests,
                                    "retained_composition_records": len(results),
                                    "composition_stack_peak": peak,
                                    "source_rule_visits": source_rules,
                                    "source_height_sum": source_heights}


def onset_power(grammar: TraceGrammar, root: int, exponent: int) -> tuple[int, dict]:
    length = grammar.nodes[root][0]
    if not length or grammar.symbol_at(root, 0) != 2:
        raise ValueError("Expected a nonempty onset-normalized actual driver")
    if not isinstance(exponent, int) or not 0 <= exponent < length:
        raise ValueError("Onset exponent must retain a nonempty history")
    output, charges = trace_operator_power(grammar, root, exponent, onset_step)
    assert charges["atomic_layer_steps"] == exponent
    assert charges["composition_requests"] == max(1, 2 * exponent - 1)
    return output, charges


def fixed_trace_power(grammar: TraceGrammar, root: int, exponent: int) -> tuple[int, dict]:
    if not isinstance(exponent, int) or exponent < 0:
        raise ValueError("Expected a nonnegative spatial exponent")
    return trace_operator_power(grammar, root, exponent, lambda source, node: source.post_transduce(node, 3))


def selected_onset_center(binary_index: str) -> dict:
    if not isinstance(binary_index, str) or not binary_index or any(
            bit not in "01" for bit in binary_index) or (
            len(binary_index) > 1 and binary_index[0] == "0"):
        raise ValueError("Expected a canonical nonnegative binary clock")
    time = int(binary_index, 2)
    depth, bit = (time + 1) // 2, (time - 1) % 2
    result = {"time": time, "input_bits": len(binary_index), "pair_depth": depth,
              "period_discovery_steps": 0, "branch_searches": 0,
              "retained_period_row_tables": 0}
    if time <= 2:
        result.update({"center": int(time != 2), "atomic_layer_steps": 0,
                       "composition_requests": 0, "retained_rules": 0,
                       "retained_transductions": 0})
        return result
    grammar, length = TraceGrammar(), time - 1
    root = grammar.repeat(grammar.from_symbols([2, 0]), length // 2)
    if length % 2:
        root = grammar.concatenate(root, 3)
    initial_root, initial_rules = root, len(grammar.nodes)
    root, charges = onset_power(grammar, root, depth - 2)
    pair = grammar.action(root, 0)
    result.update(charges)
    result.update({"center": (pair >> bit) & 1, "selected_bit": bit,
                   "selected_pair": pair, "initial_root": initial_root,
                   "final_root": root, "initial_driver_length": length,
                   "final_driver_length": grammar.nodes[root][0],
                   "final_driver_action": grammar.nodes[root][3],
                   "initial_rules": initial_rules, "retained_rules": len(grammar.nodes),
                   "retained_transductions": len(grammar.transductions),
                   "concat_requests": grammar.concat_requests,
                   "cost_scope": "charged grammar counts; binary composition still evaluates every spatial layer"})
    assert result["final_driver_length"] == time - depth + 1
    return result


def selected_fixed_trace_center(binary_index: str) -> dict:
    if not isinstance(binary_index, str) or not binary_index or any(
            bit not in "01" for bit in binary_index) or (
            len(binary_index) > 1 and binary_index[0] == "0"):
        raise ValueError("Expected a canonical nonnegative binary clock")
    time = int(binary_index, 2)
    if time <= 2:
        return {"time": time, "center": int(time != 2), "atomic_layer_steps": 0,
                "retained_rules": 0, "period_discovery_steps": 0, "branch_searches": 0}
    depth, bit = (time + 1) // 2, (time - 1) % 2
    length = time - depth
    grammar = TraceGrammar()
    root = grammar.repeat(grammar.from_symbols([0, 2]), length // 2)
    if length % 2:
        root = grammar.concatenate(root, 1)
    initial_rules = len(grammar.nodes)
    root, charges = fixed_trace_power(grammar, root, depth - 2)
    pair = grammar.action(root, 3)
    return {"time": time, "center": (pair >> bit) & 1, "selected_pair": pair,
            "spatial_exponent": depth - 2, "suffix_length": length, **charges,
            "initial_rules": initial_rules, "retained_rules": len(grammar.nodes),
            "retained_post_transductions": len(grammar.post_transductions),
            "period_discovery_steps": 0, "branch_searches": 0,
            "actual_size_scope": "finite counters; no uniform sublinear bound"}


def selected_half_time_center(time: int) -> dict:
    if not isinstance(time, int) or time < 0:
        raise ValueError("Expected a nonnegative singleton clock")
    if time <= 2:
        return {"time": time, "center": int(time != 2), "physical_cell_updates": 0,
                "itinerary_cell_updates": 0}
    depth, bit = (time + 1) // 2, (time - 1) % 2
    h, suffix_length = depth - 2, time - depth
    clock = 2 * (suffix_length // 2 + 1)
    precision = h + 2
    row = 0
    for _ in range(clock):
        row = c_step_scalar(row, 2 * precision)
    itinerary = phi_scalar(row, precision)
    digit = (itinerary >> (2 * (h + 1))) & 3
    previous = (itinerary >> (2 * h)) & 3 if h else 0
    inverse = suffix_length % 2 == 0
    if inverse:
        digit = PERM[FOLLOW[previous]].index(digit)
    return {"time": time, "center": (digit >> bit) & 1, "selected_pair": digit,
            "half_clock": clock, "itinerary_precision": precision,
            "selected_itinerary_digit": h + 1, "inverse_A_readout": inverse,
            "previous_itinerary_digit": h if inverse and h else None,
            "physical_cell_updates": 2 * precision * clock,
            "itinerary_cell_updates": precision * (precision - 1),
            "cost_scope": "full fine prefix constructed; not a selected-only sublinear lift"}


def check_post_powering() -> dict:
    def physical_post(word: list[int], entry: int) -> list[int]:
        state, output = entry, []
        for symbol in word:
            c, d = int(symbol == 2), int(symbol == 1)
            a, b = state & 1, state >> 1
            state = ((30 >> (4 * a + 2 * c + d)) & 1) + 2 * (
                (30 >> (4 * b + 2 * a + c)) & 1)
            output.append(min(state, 2))
        return output

    grammar, cases = TraceGrammar(), 0
    for length in range(5):
        for code in range(3 ** length):
            word, number = [], code
            for _ in range(length):
                word.append(number % 3)
                number //= 3
            root = grammar.from_symbols(word)
            for entry in range(4):
                output = grammar.post_transduce(root, entry)
                assert grammar.expand(output) == physical_post(word, entry)
                assert grammar.nodes[output][0] == grammar.nodes[root][0]
                assert grammar.nodes[output][4] == grammar.nodes[root][4]
                cases += 1
    powers = []
    for length in range(1, 9):
        word = [2 * (index % 2) for index in range(length)]
        root = grammar.from_symbols(word)
        expected = word
        for exponent in range(8):
            output, charges = fixed_trace_power(grammar, root, exponent)
            assert grammar.expand(output) == expected
            assert charges["atomic_layer_steps"] <= exponent
            powers.append({"length": length, "exponent": exponent, **charges})
            expected = physical_post(expected, 3)
    small = TraceGrammar()
    large_exponent = 1 << 80
    output, charges = fixed_trace_power(small, 1, large_exponent)
    assert output == 1 and charges["atomic_layer_steps"] == 2
    assert charges["composition_requests"] <= 2 * large_exponent.bit_length() + 4
    huge_control = {"suffix": [0], "exponent": large_exponent, "output": [0],
                    "retained_rules": len(small.nodes),
                    "retained_post_transductions": len(small.post_transductions), **charges,
                    "scope": "actual one-letter prefix only; growing center window not covered"}
    states, access, ids, transitions = [(3, 3)], [[]], {(3, 3): 0}, []
    for index, state in enumerate(states):
        following = []
        for symbol in range(3):
            updated, drive = [], symbol
            for entry in state:
                c, d = int(drive == 2), int(drive == 1)
                a, b = entry & 1, entry >> 1
                entry = ((30 >> (4 * a + 2 * c + d)) & 1) + 2 * (
                    (30 >> (4 * b + 2 * a + c)) & 1)
                updated.append(entry)
                drive = min(entry, 2)
            key = tuple(updated)
            if key not in ids:
                ids[key] = len(states)
                states.append(key)
                access.append(access[index] + [symbol])
            following.append((drive, ids[key]))
        transitions.append(following)
    assert len(states) == 16
    separators = []
    for first in range(16):
        for second in range(first + 1, 16):
            pending, seen, found = [(first, second, [])], set(), None
            for left, right, word in pending:
                if (left, right) in seen:
                    continue
                seen.add((left, right))
                for symbol in range(3):
                    out_left, next_left = transitions[left][symbol]
                    out_right, next_right = transitions[right][symbol]
                    if out_left != out_right:
                        found = word + [symbol]
                        break
                    pending.append((next_left, next_right, word + [symbol]))
                if found is not None:
                    break
            assert found is not None
            separators.append({"states": [first, second], "input": found})
    for index, word in enumerate(access):
        current = 0
        for symbol in word:
            _, current = transitions[current][symbol]
        assert current == index
    for separator in separators:
        outputs = []
        for current in separator["states"]:
            word = []
            for symbol in separator["input"]:
                emitted, current = transitions[current][symbol]
                word.append(emitted)
            outputs.append(word)
        assert outputs[0] != outputs[1]
    centers, half_centers = [], []
    for time in range(65):
        result = selected_fixed_trace_center(format(time, "b"))
        half = selected_half_time_center(time)
        assert result["center"] == half["center"] == int(0 in physical_row(time))
        if time > 2:
            assert result["selected_pair"] == half["selected_pair"]
        centers.append(result)
        half_centers.append(half)
    selected_lift_failures = []
    for k, width, modulus, clocks in ((3, 1, 2, (0, 2)), (4, 2, 4, (8, 12)), (5, 2, 8, (20, 28))):
        fine, coarse = independent_orbit(0, 2 * k), independent_orbit(0, k)
        P, p = len(fine), len(coarse)
        assert P % (2 * p) == 0
        witnesses = []
        for clock in clocks:
            values = []
            for time, length in ((clock, k), (2 * clock, 2 * k)):
                physical = physical_row(time)
                row = sum(1 << (time - 1 - site) for site in physical if site < time)
                values.append(phi_scalar(row, length))
            y, x = values
            assert y == coarse[clock % p] and x == fine[(2 * clock) % P]
            witnesses.append({"clock": clock, "coarse_prefix": y, "fine_prefix": x,
                              "branch": (clock // p) % (P // (2 * p)),
                              "clock_phase": clock % modulus,
                              "coarse_window": (y >> (2 * (k - width))) & ((1 << (2 * width)) - 1),
                              "selected_fine_digit": (x >> (2 * (2 * k - 1))) & 3})
        first, second = witnesses
        assert all(first[field] == second[field] for field in ("branch", "clock_phase", "coarse_window"))
        assert first["selected_fine_digit"] != second["selected_fine_digit"]
        selected_lift_failures.append({"k": k, "coarse_window_width": width,
                                       "clock_modulus": modulus, "coarse_period": p,
                                       "fine_period": P, "witnesses": witnesses,
                                       "scope": "generic actual-orbit local lift, not a refutation of a diagonal-specific center algorithm"})
    diagonal_lift_failures = []
    for width, modulus, depths in ((2, 8, (14, 22)), (4, 16, (122, 138))):
        witnesses = []
        for k in depths:
            physical_rows, itineraries = [], []
            for clock in (k, 2 * k):
                physical = physical_row(clock)
                row = sum(1 << (clock - 1 - site) for site in physical if site < clock)
                physical_rows.append(row)
                itineraries.append(phi_scalar(row, clock))
            coarse, fine = itineraries
            clock, selected_digit = 4 * k - 1, 2 * k - 1
            physical = physical_row(clock)
            center_row = sum(1 << (clock - 1 - site) for site in physical if site < clock)
            selected = (fine >> (2 * selected_digit)) & 1
            assert selected == int(0 in physical) == ((center_row >> (clock - 1)) & 1)
            witnesses.append({"k": k, "clock_phase": k % modulus,
                              "coarse_window": (coarse >> (2 * (k - width))) & ((1 << (2 * width)) - 1),
                              "coarse_itinerary": coarse, "fine_itinerary": fine,
                              "selected_fine_digit": selected_digit, "selected_low_bit": selected,
                              "singleton_center_time": clock, "singleton_center": selected,
                              "complete_physical_C_rows": dict(zip((k, 2 * k, clock), physical_rows + [center_row])),
                              "branch": 0, "branch_reason": "P_k>k by the proved physical onset invariant"})
        assert witnesses[0]["clock_phase"] == witnesses[1]["clock_phase"]
        assert witnesses[0]["coarse_window"] == witnesses[1]["coarse_window"]
        assert witnesses[0]["selected_low_bit"] != witnesses[1]["selected_low_bit"]
        diagonal_lift_failures.append({"coarse_window_width": width, "clock_modulus": modulus,
                                      "witnesses": witnesses,
                                      "scope": "actual center diagonal at n=4k-1; these two proposed finite observers fail"})
    return {"post_update_original_rule_cases": cases, "fixed_prefix_power_cases": powers,
            "huge_actual_prefix_power": huge_control,
            "two_layer_compiler": {"reachable_states": states, "access_words": access,
                                   "transitions": transitions, "distinguishing_words": separators,
                                   "minimal_states": 16,
                                   "scope": "all ternary input tails; no singleton complexity lower bound"},
            "binary_clock_center_cases": centers, "actual_half_time_center_cases": half_centers,
            "clock_and_branch_local_lift_failures": selected_lift_failures,
            "actual_center_diagonal_lift_failures": diagonal_lift_failures,
            "remaining_construction": "power the fixed-prefix post-update operator on the growing alternating center window with total o(n) charged work"}


def check_onset_powering() -> dict:
    def physical_transduce_tail(word: list[int]) -> list[int]:
        state, output = 3, []
        for symbol in word[1:]:
            output.append(min(state, 2))
            c, d = int(symbol == 2), int(symbol == 1)
            a, b = state & 1, state >> 1
            state = ((30 >> (4 * a + 2 * c + d)) & 1) + 2 * (
                (30 >> (4 * b + 2 * a + c)) & 1)
        return output

    grammar, step_cases, power_cases, nested_repair_cases = TraceGrammar(), 0, 0, 0
    for length in range(1, 6):
        for code in range(3 ** (length - 1)):
            word, number = [2], code
            for _ in range(length - 1):
                word.append(number % 3)
                number //= 3
            root = grammar.from_symbols(word)
            following = onset_step(grammar, root)
            physical_following = physical_transduce_tail(word)
            assert grammar.expand(following) == physical_following
            _, U, V, W = nested_summary([(int(symbol == 2), int(symbol == 1)) for symbol in word])
            repaired_action = U[0], 1 ^ V[0], W[0]
            assert grammar.nodes[following][3] == repaired_action
            for entry in range(4):
                state = entry
                for symbol in physical_following:
                    c, d = int(symbol == 2), int(symbol == 1)
                    a, b = state & 1, state >> 1
                    state = ((30 >> (4 * a + 2 * c + d)) & 1) + 2 * (
                        (30 >> (4 * b + 2 * a + c)) & 1)
                assert state == grammar.action(following, entry)
                nested_repair_cases += 1
            step_cases += 1
            expected = word
            for exponent in range(length):
                output, charges = onset_power(grammar, root, exponent)
                assert grammar.expand(output) == expected
                assert charges["atomic_layer_steps"] == exponent
                assert charges["composition_requests"] == max(1, 2 * exponent - 1)
                power_cases += 1
                expected = physical_transduce_tail(expected)
    complete_rows, row = [], 0
    for time in range(34):
        physical = physical_row(time)
        reconstructed = sum(1 << (time - 1 - site) for site in physical if site < time)
        assert reconstructed == row
        complete_rows.append(row)
        row = c_step_packed(row)
    witnesses = []
    for depth in (1, 2):
        word = [min((complete_rows[time] >> (2 * depth - 2)) & 3, 2)
                for time in range(depth, depth + 5)]
        root = grammar.from_symbols(word)
        following = onset_step(grammar, root)
        expected = [min((complete_rows[time] >> (2 * depth)) & 3, 2)
                    for time in range(depth + 1, depth + 5)]
        assert grammar.expand(following) == expected == physical_transduce_tail(word)
        endpoint = grammar.action(following, 0)
        assert endpoint == (complete_rows[depth + 5] >> (2 * depth + 2)) & 3
        witnesses.append({"actual_driver_depth": depth, "start": depth, "length": 5,
                          "normalized_word": word, "action": grammar.nodes[root][3],
                          "following_word": expected, "following_action": grammar.nodes[following][3],
                          "next_parent_zero_entry_endpoint": endpoint,
                          "complete_physical_C_row_at_endpoint": complete_rows[depth + 5]})
    assert [item["normalized_word"] for item in witnesses] == [[2, 0, 2, 0, 2], [2, 1, 2, 2, 1]]
    assert witnesses[0]["action"] == witnesses[1]["action"] == (1, 0, 0)
    assert [item["following_action"] for item in witnesses] == [(0, 1, 0), (0, 0, 1)]
    assert [item["next_parent_zero_entry_endpoint"] for item in witnesses] == [0, 2]
    nested_witnesses = []
    for depth in (1, 2):
        word = [min((complete_rows[time] >> (2 * depth - 2)) & 3, 2)
                for time in range(depth, depth + 31)]
        root = grammar.from_symbols(word)
        following = onset_step(grammar, root)
        next_root = onset_step(grammar, following)
        following_word, next_word = grammar.expand(following), grammar.expand(next_root)
        assert following_word == physical_transduce_tail(word)
        assert next_word == physical_transduce_tail(following_word)
        for offset, actual_word in ((1, following_word), (2, next_word)):
            assert actual_word == [min((complete_rows[time] >> (2 * (depth + offset) - 2)) & 3, 2)
                                   for time in range(depth + offset, depth + 31)]
        signature = nested_summary([(int(symbol == 2), int(symbol == 1)) for symbol in word])
        following_signature = nested_summary(
            [(int(symbol == 2), int(symbol == 1)) for symbol in following_word])
        endpoint = grammar.action(next_root, 0)
        assert endpoint == (complete_rows[depth + 31] >> (2 * (depth + 2))) & 3
        nested_witnesses.append({"actual_driver_depth": depth, "start": depth, "length": 31,
                                 "normalized_word": word, "signature": signature,
                                 "following_word": following_word, "following_signature": following_signature,
                                 "two_step_word": next_word, "two_step_endpoint": endpoint,
                                 "complete_physical_C_row_at_endpoint": complete_rows[depth + 31]})
    assert nested_witnesses[0]["signature"] == nested_witnesses[1]["signature"]
    assert nested_witnesses[0]["signature"] == (
        (0, 1, 0), (0, 1, 1, 1), (1, 1, 1), (0, 1, 1, 1))
    assert nested_witnesses[0]["following_signature"] != nested_witnesses[1]["following_signature"]
    assert [item["two_step_endpoint"] for item in nested_witnesses] == [0, 3]
    centers = []
    for time in range(65):
        result = selected_onset_center(format(time, "b"))
        assert result["center"] == int(0 in physical_row(time))
        if time >= 3:
            row, states = 0, []
            depth = result["pair_depth"]
            for clock in range(time + 1):
                states.append((row >> (2 * depth - 2)) & 3)
                row = c_step_scalar(row, 2 * depth)
            assert result["selected_pair"] == states[-1]
            assert result["atomic_layer_steps"] == depth - 2
            assert result["composition_stack_peak"] <= max(1, (depth - 2).bit_length() + 1)
        centers.append(result)
    rejected = []
    for binary_index in ("", "00", "010", "2", "-1", 1):
        try:
            selected_onset_center(binary_index)
        except ValueError:
            rejected.append(binary_index)
        else:
            raise AssertionError("Malformed binary clock was accepted")
    root = grammar.from_symbols([2, 0])
    for exponent in (-1, 2, 3):
        try:
            onset_power(grammar, root, exponent)
        except ValueError:
            rejected.append({"exponent": exponent})
        else:
            raise AssertionError("Onset power discarded the required history")
    return {"counterfactual_assumption": "P_(2k)>P_k provisionally granted only for the completion test; not used by the repaired horizon algorithm",
            "one_step_original_rule_cases": step_cases, "powered_original_rule_cases": power_cases,
            "normalized_nested_repair_cases": nested_repair_cases,
            "normalized_action_collision": witnesses,
            "normalized_nested_signature_collision": nested_witnesses,
            "collision_complete_physical_C_rows": complete_rows,
            "binary_clock_center_cases": centers, "rejected_inputs": rejected,
            "uniform_correctness_scope": "proved in canonical section 8.5; finite controls do not establish sublinear work",
            "remaining_failed_step": "balanced power syntax has logarithmic stack depth but exactly h atomic spatial transductions"}


def check_trace_grammars(witnesses: list[dict]) -> dict:
    grammar, cases, seams = TraceGrammar(), 0, 0
    for length in range(5):
        for code in range(1 << (2 * length)):
            driver = [((code >> (2 * time)) & 1, (code >> (2 * time + 1)) & 1)
                      for time in range(length)]
            symbols = [min(d + 2 * c, 2) for c, d in driver]
            root = grammar.from_symbols(symbols)
            for entry in range(64):
                actual, trace = entry, []
                for c, d in driver:
                    trace.append(actual)
                    bits = [(actual >> site) & 1 for site in range(6)]
                    lower = [d, c] + bits
                    actual = sum(((30 >> (4 * lower[site + 2] + 2 * lower[site + 1]
                                           + lower[site])) & 1) << site for site in range(6))
                current, endpoint = root, 0
                for pair in range(3):
                    state = (entry >> (2 * pair)) & 3
                    endpoint |= grammar.action(current, state) << (2 * pair)
                    transformed = grammar.transduce(current, state)
                    expected = [min((row >> (2 * pair)) & 3, 2) for row in trace]
                    assert grammar.expand(transformed) == expected
                    current = transformed
                assert endpoint == actual
                cases += 1
            for split in range(length + 1):
                combined = grammar.concatenate(grammar.from_symbols(symbols[:split]),
                                               grammar.from_symbols(symbols[split:]))
                assert grammar.expand(combined) == symbols
                for state in range(4):
                    assert grammar.action(combined, state) == grammar.action(root, state)
                    assert grammar.expand(grammar.transduce(combined, state)) == grammar.expand(
                        grammar.transduce(root, state))
                seams += 1
    minimal_letter_actions = [[grammar.action(symbol + 1, state) for state in range(4)]
                             for symbol in range(3)]
    assert len({tuple(action) for action in minimal_letter_actions}) == 3
    witness_grammar, source_records = regenerate_trace_prefixes(2)
    source_root, separated = source_records[-1]["root"], []
    source_rows, row = [], 0
    for _ in range(33):
        source_rows.append(row)
        row = c_step_scalar(row, 4)
    interval_cases = 0
    for start in range(16):
        for length in range(18):
            root = witness_grammar.periodic_interval(source_root, start, length)
            assert witness_grammar.expand(root) == [min((row >> 2) & 3, 2)
                                                    for row in source_rows[start:start + length]]
            interval_cases += 1
    for witness in witnesses:
        symbols = [min(d + 2 * c, 2) for c, d in witness["driver"]]
        root = witness_grammar.periodic_interval(source_root, witness["start"], witness["length"])
        assert witness_grammar.expand(root) == symbols
        roots, endpoints, output = [root], [], 0
        for pair in range(3):
            entry = (witness["six_bit_entry"] >> (2 * pair)) & 3
            endpoint = witness_grammar.action(root, entry)
            endpoints.append(endpoint)
            output |= endpoint << (2 * pair)
            root = witness_grammar.transduce(root, entry)
            roots.append(root)
        assert output == witness["six_bit_output"]
        separated.append({"start": witness["start"], "length": witness["length"],
                          "source_phase_mod_period": witness["start"] % source_records[-1]["period"],
                          "reduced_driver": symbols, "successive_roots": roots,
                          "pair_endpoints": endpoints, "six_bit_output": output})
    assert separated[0]["reduced_driver"] != separated[1]["reduced_driver"]
    assert [item["pair_endpoints"] for item in separated] == [[2, 0, 2], [2, 0, 3]]
    initial_rules = len(witness_grammar.nodes)
    wide_start, wide_length = (1 << 100) + 14, (1 << 80) + 1
    wide_root = witness_grammar.periodic_interval(source_root, wide_start, wide_length)
    assert witness_grammar.nodes[wide_root][0] == wide_length
    for position in (0, 1, wide_length - 1):
        assert witness_grammar.symbol_at(wide_root, position) == min(
            (source_rows[(wide_start + position) % 8] >> 2) & 3, 2)
    wide_interval = {"start": wide_start, "length": wide_length, "root": wide_root,
                     "new_rules": len(witness_grammar.nodes) - initial_rules,
                     "selected_positions": [0, 1, wide_length - 1]}
    assert wide_interval["new_rules"] <= 2 * wide_length.bit_length() + 4 * source_records[-1]["height"] + 10
    synthetic = TraceGrammar()
    synthetic_root = synthetic.repeat(synthetic.from_symbols([0, 0, 0, 2]), 16)
    synthetic_word = synthetic.expand(synthetic_root)
    synthetic_rows, synthetic_row = [0], 0
    for symbol in synthetic_word:
        c, d = int(symbol == 2), int(symbol == 1)
        lower = [d, c] + [(synthetic_row >> site) & 1 for site in range(6)]
        synthetic_row = sum(((30 >> (4 * lower[site + 2] + 2 * lower[site + 1]
                                     + lower[site])) & 1) << site for site in range(6))
        synthetic_rows.append(synthetic_row)
    assert synthetic_row == 0
    synthetic_summaries = []
    for onset in range(3, 6):
        assert [synthetic.symbol_at(synthetic_root, index) for index in range(onset + 1)] == [0] * onset + [2]
        assert synthetic.action(synthetic_root, 0) == 0
        synthetic_summaries.append(synthetic.nodes[synthetic_root][3])
        synthetic_root = synthetic.transduce(synthetic_root, 0)
    actual_grammar, records = regenerate_trace_prefixes(16)
    assert len({record["root"] for record in records}) == len(records)
    for record in records:
        root, depth = record["root"], record["depth"]
        assert record["period"] > depth
        assert [actual_grammar.symbol_at(root, index) for index in range(depth + 1)] == [0] * depth + [2]
    gates = [grammar_return_gate(actual_grammar, records, k) for k in range(1, 17)]
    maximum_period = max(record["period"] for record in records)
    assert maximum_period == 4096
    row, first_returns, oracle_samples, pair_cases = 0, {}, {0: 0}, 0
    width = 64
    for time in range(maximum_period + 1):
        for record in records:
            depth, period = record["depth"], record["period"]
            if time < period:
                assert read_trace_pair(actual_grammar, records, depth, time) == (
                    (row >> (2 * depth - 2)) & 3)
                pair_cases += 1
            if time and depth not in first_returns and row & ((1 << (2 * depth)) - 1) == 0:
                first_returns[depth] = {"period": time, "physical_C_prefix_at_return": row}
            if time in (1, period - 1):
                oracle_samples[time] = row
        if time < maximum_period:
            following = c_step_scalar(row, width)
            assert following == c_step_packed(row) & ((1 << width) - 1)
            row = following
    large_clock_cases = 0
    for record, gate in zip(records, gates):
        depth, period = record["depth"], record["period"]
        assert first_returns[depth]["period"] == period
        physical = first_returns[depth]["physical_C_prefix_at_return"] & ((1 << (4 * depth)) - 1)
        nonfixed = ((physical & -physical).bit_length() - 1) // 2 if physical else None
        assert gate["rate_condition_holds"] == bool(physical)
        assert gate["first_nonfixed_depth"] == nonfixed
        assert nonfixed is not None and gate["nonfixed_pair"] == (physical >> (2 * nonfixed)) & 3
        gate["independent_physical_C_prefix_at_return"] = physical
        for phase in sorted({0, 1, period - 1}):
            for cycles in (0, 1, 1 << 80):
                time = cycles * period + phase
                assert read_trace_pair(actual_grammar, records, depth, time) == (
                    (oracle_samples[phase] >> (2 * depth - 2)) & 3)
                large_clock_cases += 1
    centers = []
    for time in range(33):
        if not time:
            center = 1
        else:
            pair = read_trace_pair(actual_grammar, records, (time + 1) // 2, time)
            center = (pair >> ((time - 1) % 2)) & 1
        assert center == int(0 in physical_row(time))
        centers.append(center)
    rejected = []
    for prefix in (-1, 3):
        try:
            actual_grammar.prefix_state(records[0]["root"], prefix)
        except ValueError:
            rejected.append(prefix)
        else:
            raise AssertionError("Out-of-history prefix was accepted")
    for entry in (-1, 4):
        try:
            actual_grammar.transduce(records[0]["root"], entry)
        except ValueError:
            rejected.append(entry)
        else:
            raise AssertionError("Out-of-range entry was accepted")
    return {"all_six_column_truth_table_cases": cases, "composition_seams": seams,
            "minimal_three_letter_actions": minimal_letter_actions,
            "separated_third_pair_witnesses": separated,
            "witness_source_period_regeneration": source_records,
            "physical_periodic_interval_cases": interval_cases,
            "wide_interval_control": wide_interval,
            "synthetic_front_prefix_control": {"scope": "externally supplied driver, not an actual singleton history",
                                               "block": [0, 0, 0, 2], "copies": 16, "length": 64,
                                               "fixed_tail_summaries": synthetic_summaries,
                                               "six_bit_tail_rows": synthetic_rows},
            "witness_grammar_rules": witness_grammar.nodes,
            "actual_prefix_certificates": records, "actual_gate_certificates": gates,
            "independent_first_returns": first_returns, "independent_physical_prefix_width": width,
            "independent_physical_cell_transitions": width * maximum_period,
            "selected_pair_cases": pair_cases, "large_binary_clock_cases": large_clock_cases,
            "selected_singleton_centers": centers, "rejected_prefixes_and_entries": rejected,
            "source_rule_sum_for_period_regeneration": sum(record["reachable_rules"] for record in records[:-1]),
            "retained_rules_after_gate_queries": len(actual_grammar.nodes),
            "retained_transductions_after_gate_queries": len(actual_grammar.transductions),
            "retained_period_row_tables": 0,
            "construction_cost_scope": "compressed rule counts; multitape costs proved in canonical section 8.4"}


NESTED_IDENTITY = ((0, 0, 0), (0, 0, 0, 0), (0, 0, 0), (0, 0, 0, 0))


def affine_value(coefficients: tuple[int, int, int], code: int) -> int:
    constant, low, high = coefficients
    return constant ^ (low * (code & 1)) ^ (high * (code >> 1))


def compose_nested(first: tuple, second: tuple) -> tuple:
    root, U, V, W = first
    following_root, X, Y, Z = second
    A, B, E = root
    combined_U, combined_V, combined_W = [], [], []
    for code in range(4):
        a, b = code & 1, code >> 1
        middle = (a ^ A) + 2 * (b ^ (B * a) ^ E)
        pulled_Y = affine_value(Y, middle)
        combined_U.append(U[code] ^ X[middle])
        combined_V.append(affine_value(V, code) ^ pulled_Y)
        combined_W.append(W[code] ^ Z[middle] ^ (pulled_Y * U[code]))
    assert combined_V[3] == combined_V[0] ^ combined_V[1] ^ combined_V[2]
    affine_V = (combined_V[0], combined_V[0] ^ combined_V[1], combined_V[0] ^ combined_V[2])
    return compose(root, following_root), tuple(combined_U), affine_V, tuple(combined_W)


def nested_letter(c: int, d: int) -> tuple:
    return ((c | d, 1 ^ c, c), (0, 1, 1, 1), (1, 0, 1), (0, 0, 1, 1))


def nested_summary(driver: list[tuple[int, int]]) -> tuple:
    result = NESTED_IDENTITY
    for c, d in driver:
        result = compose_nested(result, nested_letter(c, d))
    return result


def regenerate_nested_return(depth: int) -> dict:
    if not isinstance(depth, int) or depth < 1:
        raise ValueError("Expected positive driver depth")
    row, period, signature = 0, 0, NESTED_IDENTITY
    while True:
        c, d = (row >> (2 * depth - 1)) & 1, (row >> (2 * depth - 2)) & 1
        signature = compose_nested(signature, nested_letter(c, d))
        row = c_step_scalar(row, 2 * depth)
        period += 1
        if not row:
            break
        assert period < 1 << (2 * depth)
    return {"signature": signature, "period": period,
            "physical_cell_transitions": 2 * depth * period,
            "signature_letter_updates": period, "retained_period_tables": 0}


def nested_action(signature: tuple, entry: int) -> int:
    (A, B, E), U, V, W = signature
    a, b, u, v = [(entry >> site) & 1 for site in range(4)]
    code = a + 2 * b
    return ((a ^ A) + 2 * (b ^ (B * a) ^ E) + 4 * (u ^ U[code])
            + 8 * (v ^ (affine_value(V, code) * u) ^ W[code]))


def check_nested_summaries() -> dict:
    cases, seams = 0, 0
    for length in range(5):
        for code in range(1 << (2 * length)):
            driver = [((code >> (2 * time)) & 1, (code >> (2 * time + 1)) & 1)
                      for time in range(length)]
            signature = nested_summary(driver)
            _, U, V, _ = signature
            assert U[0] ^ U[1] ^ U[2] ^ U[3] == V[2] == length % 2
            for entry in range(16):
                actual = entry
                for c, d in driver:
                    a, b, u, v = [(actual >> site) & 1 for site in range(4)]
                    neighborhoods = (4 * a + 2 * c + d, 4 * b + 2 * a + c,
                                     4 * u + 2 * b + a, 4 * v + 2 * u + b)
                    actual = sum(((30 >> neighborhood) & 1) << site
                                 for site, neighborhood in enumerate(neighborhoods))
                assert nested_action(signature, entry) == actual
                cases += 1
            for split in range(length + 1):
                assert compose_nested(nested_summary(driver[:split]), nested_summary(driver[split:])) == signature
                seams += 1
    row, rows = 0, []
    for _ in range(19):
        rows.append(row)
        row = c_step_packed(row)
    witnesses = []
    for start in (4, 16):
        driver = [((rows[time] >> 3) & 1, (rows[time] >> 2) & 1) for time in range(start, start + 2)]
        signature = nested_summary(driver)
        entry, actual_output = (rows[start] >> 4) & 15, (rows[start + 2] >> 4) & 15
        assert nested_action(signature, entry) == actual_output
        witnesses.append({"start": start, "signature": signature, "entry": entry,
                          "output": actual_output})
    assert witnesses[0]["signature"] != witnesses[1]["signature"]
    assert [item["output"] for item in witnesses] == [8, 12]
    row, rows = 0, []
    for _ in range(59):
        rows.append(row)
        row = c_step_packed(row)
    next_witnesses = []
    for start in (14, 42):
        complete_rows = rows[start:start + 17]
        for offset, actual in enumerate(complete_rows):
            time = start + offset
            physical = physical_row(time)
            reconstructed = sum(1 << (time - 1 - site) for site in physical if site < time)
            assert reconstructed == actual
        driver = [((rows[time] >> 3) & 1, (rows[time] >> 2) & 1)
                  for time in range(start, start + 16)]
        signature = nested_summary(driver)
        entry, output = (rows[start] >> 4) & 63, (rows[start + 16] >> 4) & 63
        assert entry == 14 and rows[start] & 3 == 0
        assert nested_action(signature, entry & 15) == output & 15 == 2
        next_witnesses.append({"start": start, "length": 16, "driver": driver,
                               "signature": signature, "six_bit_entry": entry,
                               "six_bit_output": output, "third_pair_output": output >> 4,
                               "complete_physical_C_rows": complete_rows})
    assert next_witnesses[0]["signature"] == next_witnesses[1]["signature"]
    assert next_witnesses[0]["signature"] == ((0, 0, 0), (1, 1, 1, 1), (0, 0, 0), (1, 0, 1, 0))
    assert [item["third_pair_output"] for item in next_witnesses] == [2, 3]
    certificates = []
    for depth in range(1, 7):
        period = len(independent_orbit(0, depth))
        following_period = len(independent_orbit(0, depth + 2))
        row, driver = 0, []
        for _ in range(period):
            driver.append(((row >> (2 * depth - 1)) & 1, (row >> (2 * depth - 2)) & 1))
            row = c_step_packed(row)
        signature = nested_summary(driver)
        regenerated = regenerate_nested_return(depth)
        assert regenerated["signature"] == signature and regenerated["period"] == period
        state, states = 0, []
        while True:
            state = nested_action(signature, state)
            states.append(state)
            if not state:
                break
            assert len(states) < 16
        assert nested_action(signature, 0) == (row >> (2 * depth)) & 15
        assert following_period == period * len(states)
        certificates.append({"depth": depth, "period": period, "signature": signature,
                             "four_bit_return_states": states, "two_depth_factor": len(states),
                             "following_period": following_period, "regeneration": regenerated})
    return {"all_four_column_entry_states_checked": cases, "composition_seams": seams,
            "signature_bits_excluding_length": 14, "separated_actual_witnesses": witnesses,
            "actual_third_pair_collision": next_witnesses,
            "independent_complete_rows_for_third_pair_collision": 34,
            "actual_two_depth_period_certificates": certificates}


def check_pair_summaries() -> dict:
    cases, seams = 0, 0
    for length in range(5):
        for code in range(1 << (2 * length)):
            driver = [((code >> (2 * time)) & 1, (code >> (2 * time + 1)) & 1)
                      for time in range(length)]
            A, B, E = summary(driver)
            for a in (0, 1):
                for b in (0, 1):
                    actual_a, actual_b = a, b
                    for c, d in driver:
                        actual_a, actual_b = pair_step(actual_a, actual_b, c, d)
                    assert (actual_a, actual_b) == (a ^ A, b ^ (B * a) ^ E)
                    cases += 1
            for split in range(length + 1):
                assert compose(summary(driver[:split]), summary(driver[split:])) == (A, B, E)
                seams += 1
    factor_certificates = []
    for depth in range(1, 7):
        prefix_period = len(independent_orbit(0, depth))
        following_period = len(independent_orbit(0, depth + 1))
        row, driver = 0, []
        for _ in range(prefix_period):
            driver.append(((row >> (2 * depth - 1)) & 1, (row >> (2 * depth - 2)) & 1))
            row = c_step_packed(row)
        A, B, E = summary(driver)
        factor = 4 if A == B == 1 else 2 if A or E else 1
        assert following_period == prefix_period * factor
        factor_certificates.append({"depth": depth, "period": prefix_period,
                                    "summary": [A, B, E], "factor": factor,
                                    "following_period": following_period})
    full_rows, row = [], 0
    for _ in range(19):
        full_rows.append(row)
        row = c_step_packed(row)
    witness = []
    for start in (4, 16):
        driver = [((full_rows[time] >> 3) & 1, (full_rows[time] >> 2) & 1)
                  for time in range(start, start + 2)]
        assert summary(driver) == (0, 0, 0)
        assert (full_rows[start] >> 4) & 15 == 12
        witness.append({"start": start, "length": 2, "driver": driver,
                        "summary": [0, 0, 0], "upper_four_entry_bits": [0, 0, 1, 1],
                        "grandparent_output": (full_rows[start + 2] >> 6) & 3,
                        "complete_physical_C_rows": full_rows[start:start + 3]})
    assert [item["grandparent_output"] for item in witness] == [2, 3]
    return {"all_parent_states_checked": cases, "composition_seams": seams,
            "actual_period_factor_certificates": factor_certificates,
            "actual_nested_summary_collision": witness}


def itinerary_seam(word: list[int], initial: int, inverse: bool = False) -> list[int]:
    if not isinstance(initial, int) or initial not in range(3):
        raise ValueError("Expected an A/B/C entering generator")
    if any(not isinstance(digit, int) or digit not in range(4) for digit in word):
        raise ValueError("Expected two-bit seam states")
    state, output = initial, []
    for digit in word:
        emitted = PERM[state].index(digit) if inverse else PERM[state][digit]
        output.append(emitted)
        state = FOLLOW[digit if inverse else emitted]
    return output


def alternating_seam(height: int, width: int) -> list[int]:
    if not isinstance(height, int) or not isinstance(width, int) or height < 0 or width < 0:
        raise ValueError("Expected nonnegative seam dimensions")
    word = [3] * height
    for position in range(width):
        word = itinerary_seam(word, 2 * (position % 2))
    return word


def selected_seam_center(time: int) -> dict:
    if not isinstance(time, int) or time < 0:
        raise ValueError("Expected a nonnegative singleton clock")
    if time <= 2:
        return {"time": time, "center": int(time != 2), "pair_state_updates": 0}
    depth, bit = (time + 1) // 2, (time - 1) % 2
    height, width = depth - 1, time - depth
    word = alternating_seam(height, width)
    return {"time": time, "center": (word[-1] >> bit) & 1, "selected_pair": word[-1],
            "height": height, "width": width, "pair_state_updates": height * width,
            "explicit_seam_bits": 2 * height, "seam_sweeps": width,
            "cost_scope": "explicit seam transport; quadratic work on the center diagonal"}


def seam_fingerprint(word: list[int]) -> tuple:
    return nested_summary([(digit >> 1, digit & 1) for digit in word]), tuple(word[-2:])


def seam_transport_profile(word: list[int]) -> tuple:
    rows = []
    for code in range(9):
        first, second = code % 3, code // 3
        middle = itinerary_seam(word, first)
        output = itinerary_seam(middle, second)
        final = (FOLLOW[middle[-1]], FOLLOW[output[-1]]) if word else (first, second)
        rows.append((final, tuple(output[-2:])))
    return tuple(rows)


def compose_seam_profiles(first: tuple, second: tuple) -> tuple:
    result = []
    for middle, prefix in first:
        final, suffix = second[middle[0] + 3 * middle[1]]
        result.append((final, (prefix + suffix)[-2:]))
    return tuple(result)


def independent_even_seam(height: int, width: int) -> dict:
    assert width % 2 == 0
    clock = width + 2
    physical = physical_row(clock)
    assert min(physical) == -clock and max(physical) == clock
    row = sum(1 << (clock - 1 - site) for site in physical if site < clock)
    itinerary = phi_scalar(row, height + 1)
    word = itinerary_seam(digits(itinerary >> 2, height), 0, inverse=True)
    return {"height": height, "width": width, "physical_clock": clock,
            "complete_physical_C_row": row, "itinerary_precision": height + 1,
            "physical_itinerary": itinerary, "seam": word,
            "original_rule_row_cell_updates": clock * (clock + 2),
            "original_rule_itinerary_cell_updates": height * (height + 1)}


def check_dyadic_seams(centers: list[dict]) -> dict:
    truth_cases, inverse_cases, vertical_seams = 0, 0, 0
    profile_truth_cases, profile_seams = 0, 0
    for height in range(5):
        for code in range(4 ** height):
            word = digits(code, height)
            for initial in range(3):
                output = itinerary_seam(word, initial)
                expected, preceding = [], initial
                for digit in word:
                    a, b, c, d = digit & 1, digit >> 1, preceding >> 1, preceding & 1
                    preceding = ((30 >> (4 * a + 2 * c + d)) & 1) + 2 * (
                        (30 >> (4 * b + 2 * a + c)) & 1)
                    expected.append(preceding)
                assert output == expected
                truth_cases += 1
                assert itinerary_seam(output, initial, inverse=True) == word
                inverse_cases += 1
                for cut in range(height + 1):
                    left = itinerary_seam(word[:cut], initial)
                    entry = FOLLOW[left[-1]] if left else initial
                    assert left + itinerary_seam(word[cut:], entry) == output
                    vertical_seams += 1
            profile = seam_transport_profile(word)
            for entry, (final, suffix) in enumerate(profile):
                expected, states = word, [entry % 3, entry // 3]
                for layer in range(2):
                    physical_output, preceding = [], states[layer]
                    for digit in expected:
                        a, b, c, d = digit & 1, digit >> 1, preceding >> 1, preceding & 1
                        preceding = ((30 >> (4 * a + 2 * c + d)) & 1) + 2 * (
                            (30 >> (4 * b + 2 * a + c)) & 1)
                        physical_output.append(preceding)
                    if expected:
                        states[layer] = min(physical_output[-1], 2)
                    expected = physical_output
                assert final == tuple(states) and suffix == tuple(expected[-2:])
                profile_truth_cases += 1
            for cut in range(height + 1):
                assert compose_seam_profiles(seam_transport_profile(word[:cut]),
                                             seam_transport_profile(word[cut:])) == profile
                profile_seams += 1
    grammar, duality_cases = TraceGrammar(), 0
    for width in range(9):
        root = grammar.from_symbols([2 * (position % 2) for position in range(width)])
        states = []
        for height in range(9):
            assert alternating_seam(height, width) == states
            duality_cases += 1
            states.append(grammar.action(root, 3))
            root = grammar.post_transduce(root, 3)
    selected = []
    for control in centers:
        result = selected_seam_center(control["time"])
        assert result["center"] == control["center"]
        if control["time"] > 2:
            assert result["selected_pair"] == control["selected_pair"]
        selected.append(result)

    def witness(height: int, width: int) -> dict:
        word = alternating_seam(height, width)
        middle = itinerary_seam(word, 0)
        following = itinerary_seam(middle, 2)
        physical = [independent_even_seam(height, clock) for clock in (width, width + 2)]
        assert word == physical[0]["seam"] and following == physical[1]["seam"]
        half = height // 2
        return {"height": height, "width": width, "width_phase_mod16": width % 16,
                "source_seam": word, "after_02_seam": following,
                "summary": seam_fingerprint(word), "after_02_summary": seam_fingerprint(following),
                "half_summaries": [seam_fingerprint(word[:half]), seam_fingerprint(word[half:])],
                "right_half_entering_generators": (FOLLOW[middle[half - 1]], FOLLOW[following[half - 1]]),
                "right_half_after_02_summary": seam_fingerprint(following[half:]),
                "native_transport_profile": seam_transport_profile(word),
                "native_transport_profile_after_02": seam_transport_profile(following),
                "right_half_native_transport_profile": seam_transport_profile(word[half:]),
                "independent_original_rule_certificates": physical,
                "source_and_02_pair_state_updates": height * (width + 2),
                "native_profile_pair_state_updates": 45 * height,
                "signature_letter_updates": 7 * height // 2,
                "constructor_pair_state_updates": height * (width + 47)}

    whole = [witness(4096, width) for width in (548, 1572)]
    first, second = whole
    assert first["width_phase_mod16"] == second["width_phase_mod16"] == 4
    assert first["summary"] == second["summary"] == (
        ((0, 0, 0), (1, 0, 1, 0), (0, 1, 0), (1, 0, 1, 1)), (0, 0))
    assert first["after_02_summary"] != second["after_02_summary"]
    assert [item["after_02_seam"][-1] for item in whole] == [0, 2]
    assert first["half_summaries"] != second["half_summaries"]
    assert all(item["width"] + 2 <= item["height"] // 2 for item in whole)

    repair = [witness(256, width) for width in (20, 52)]
    first, second = repair
    assert first["width_phase_mod16"] == second["width_phase_mod16"] == 4
    assert first["right_half_entering_generators"] == second["right_half_entering_generators"] == (2, 1)
    assert first["half_summaries"][1] == second["half_summaries"][1] == (NESTED_IDENTITY, (3, 1))
    assert first["right_half_after_02_summary"] == (NESTED_IDENTITY, (0, 1))
    assert second["right_half_after_02_summary"] == (NESTED_IDENTITY, (2, 1))
    assert [item["right_half_native_transport_profile"][5][1] for item in repair] == [(0, 1), (2, 1)]
    assert all(item["width"] + 2 <= item["height"] // 2 for item in repair)
    native = [witness(256, width) for width in (60, 76)]
    first, second = native
    assert first["width_phase_mod16"] == second["width_phase_mod16"] == 12
    assert first["native_transport_profile"] == second["native_transport_profile"] == (((1, 2), (1, 2)),) * 9
    assert first["source_seam"][-2:] == second["source_seam"][-2:] == [1, 2]
    assert first["after_02_seam"][-2:] == second["after_02_seam"][-2:] == [1, 2]
    assert first["native_transport_profile_after_02"] == (((1, 2), (1, 2)),) * 9
    assert second["native_transport_profile_after_02"] == (((1, 2), (2, 2)),) * 9
    for item in native:
        future = itinerary_seam(itinerary_seam(item["after_02_seam"], 0), 2)
        physical = independent_even_seam(item["height"], item["width"] + 4)
        assert future == physical["seam"]
        assert tuple(future[-2:]) == item["native_transport_profile_after_02"][6][1]
        item["after_0202_seam"] = future
        item["independent_original_rule_certificates"].append(physical)
        item["additional_02_pair_state_updates"] = 2 * item["height"]
        item["constructor_pair_state_updates"] += 2 * item["height"]
    assert all(item["width"] + 4 <= item["height"] // 2 for item in native)
    rejected = []
    for height, width in ((-1, 0), (0, -1), (1.5, 2), (2, "2")):
        try:
            alternating_seam(height, width)
        except ValueError:
            rejected.append((height, width))
        else:
            raise AssertionError("Malformed seam dimensions were accepted")
    for word, entry in (([4], 0), ([-1], 2), ([0], -1), ([0], 3)):
        try:
            itinerary_seam(word, entry)
        except ValueError:
            rejected.append((word, entry))
        else:
            raise AssertionError("Malformed seam states were accepted")
    return {"original_rule_sweep_cases": truth_cases, "inverse_cases": inverse_cases,
            "vertical_composition_seams": vertical_seams, "F3_power_duality_cases": duality_cases,
            "native_profile_original_rule_cases": profile_truth_cases,
            "native_profile_composition_seams": profile_seams,
            "binary_clock_center_cases": selected,
            "whole_seam_quotient_failure": {"witnesses": whole,
                "scope": "uniform append-02 seam quotient; not a diagonal-center collision or algorithm lower bound"},
            "split_seam_quotient_failure": {"block_length": 128, "witnesses": repair,
                "scope": "right-half summary cannot be updated even with both exact entering generators"},
            "native_transport_profile_failure": {"entering_state_rows": 9, "witnesses": native,
                "scope": "exact one-append terminal profile is not closed under the next append; no sublinear diagonal claim"},
            "rejected_dimensions_and_entries": rejected,
            "remaining_construction": "an implicit growing seam with exact recursive transport and total o(n) construction and readout"}


def main() -> None:
    here = Path(__file__).resolve()
    report = {"scope": "exact prefix-regeneration algorithm and witnesses; global rate inequality and P3 remain open",
              "source_sha256": hashlib.sha256(here.read_bytes()).hexdigest(),
              "regeneration": check_regeneration(), "newton_bridge": check_newton_bridge(),
              "pair_summaries": check_pair_summaries(),
              "nested_summaries": check_nested_summaries(),
              "return_gates": check_return_gates(), "selected_reconstruction": check_reconstruction(),
              "independent_singleton_center_controls": check_singleton_connection()}
    report["trace_grammars"] = check_trace_grammars(
        report["nested_summaries"]["actual_third_pair_collision"])
    report["onset_powering"] = check_onset_powering()
    report["fixed_prefix_powering"] = check_post_powering()
    report["dyadic_seams"] = check_dyadic_seams(report["fixed_prefix_powering"]["binary_clock_center_cases"])
    here.with_name("verification.json").write_text(json.dumps(report, indent=2) + "\n")
    summary = {"status": "PASS", "source_sha256": report["source_sha256"],
               "decoder_certificates": report["regeneration"]["actual_zero_orbit_certificates"],
               "degree_pair_witness": report["newton_bridge"]["leading_degree_pair_collision"],
               "nested_truth_table_cases": report["nested_summaries"]["all_four_column_entry_states_checked"],
               "restricted_root_seed": report["return_gates"]["restricted_root_counterexample"]["physical_seed"],
               "selected_digit_cases": report["selected_reconstruction"]["selected_digit_cases"],
               "trace_grammar_six_column_cases": report["trace_grammars"]["all_six_column_truth_table_cases"],
               "trace_grammar_gate_depths": [gate["first_nonfixed_depth"]
                                            for gate in report["trace_grammars"]["actual_gate_certificates"]],
               "onset_center_cases": len(report["onset_powering"]["binary_clock_center_cases"]),
               "onset_power_cases": report["onset_powering"]["powered_original_rule_cases"],
               "onset_nested_repair_cases": report["onset_powering"]["normalized_nested_repair_cases"]}
    summary["fixed_prefix_center_cases"] = len(report["fixed_prefix_powering"]["binary_clock_center_cases"])
    summary["post_update_truth_table_cases"] = report["fixed_prefix_powering"]["post_update_original_rule_cases"]
    summary["dyadic_seam_truth_table_cases"] = report["dyadic_seams"]["original_rule_sweep_cases"]
    summary["dyadic_seam_center_cases"] = len(report["dyadic_seams"]["binary_clock_center_cases"])
    summary["native_profile_truth_table_cases"] = report["dyadic_seams"]["native_profile_original_rule_cases"]
    summary["native_profile_composition_seams"] = report["dyadic_seams"]["native_profile_composition_seams"]
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
