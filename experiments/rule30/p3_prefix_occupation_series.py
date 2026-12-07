"""Ordered prefix series, paid Cartier queries, and exact lossy-specialization controls.

Uses only supplied words and the saved32x3 B-zero orbit. No new orbit census.
Permutations act on columns; compose(after,before) means after o before.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

GROUP = tuple((sign, offset) for sign in (1, -1) for offset in range(4))
IDENTITY = (1, 0)
LETTERS = ((-1, 0), (1, 1), (-1, 3), (-1, 3))


def compose(after, before):
    a, b = after
    c, d = before
    return a * c, (a * d + b) % 4


def apply(g, state):
    return (g[0] * state + g[1]) % 4


def matrix(g):
    return tuple(tuple(int(row == apply(g, col)) for col in range(4))
                 for row in range(4))


def madd(a, b):
    return tuple(tuple(x + y for x, y in zip(u, v)) for u, v in zip(a, b))


def mmul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(4))
                       for j in range(4)) for i in range(4))


ZERO_MATRIX = ((0,) * 4,) * 4
IDENTITY_MATRIX = matrix(IDENTITY)


def prefix_actions(labels):
    result = [IDENTITY]
    for label in labels:
        result.append(compose(label, result[-1]))
    return result


def digit_labels(word):
    if any(d not in range(4) for d in word):
        raise ValueError("Expected base-four digits")
    return [LETTERS[d] for d in word]


def serial_transduce(word, incoming=0):
    """Independent arithmetic scan, including the physical entering state."""
    out, state = [], incoming
    for digit in word:
        if digit == 0:
            state = (-state) % 4
        elif digit == 1:
            state = (state + 1) % 4
        elif digit in (2, 3):
            state = 3 - state
        else:
            raise ValueError("Expected base-four digits")
        out.append(state)
    return out


def occupation(word):
    actions = prefix_actions(digit_labels(word))
    total = ZERO_MATRIX
    for action in actions[1:]:
        total = madd(total, matrix(action))
    return total, actions[-1]


class CartierQuery:
    """Query one prefix product using an explicit eight-selector coefficient oracle.

    oracle(g,t) must be one-hot in g at every requested t. No oracle evaluation
    is free: every call is counted. Lazy pairing preserves all ordered input.
    With a plain coefficient oracle this visits N leaves, not log(N) leaves.
    """
    def __init__(self, oracle):
        self.oracle = oracle
        self.stats = {"selector_coefficient_calls": 0, "leaf_labels": 0,
                      "group_compositions": 0, "maximum_pair_level": 0,
                      "prefix_recursion_calls": 0}

    def product(self, after, before):
        self.stats["group_compositions"] += 1
        return compose(after, before)

    def block_label(self, level, index):
        self.stats["maximum_pair_level"] = max(level, self.stats["maximum_pair_level"])
        if level == 0:
            values = []
            for g in GROUP:
                bit = self.oracle(g, index)
                self.stats["selector_coefficient_calls"] += 1
                if bit not in (0, 1):
                    raise ValueError("Selectors must be binary")
                if bit:
                    values.append(g)
            if len(values) != 1:
                raise ValueError("Selectors must be one-hot at every requested position")
            self.stats["leaf_labels"] += 1
            return values[0]
        first = self.block_label(level - 1, 2 * index)
        second = self.block_label(level - 1, 2 * index + 1)
        return self.product(second, first)

    def _prefix(self, n, level):
        self.stats["prefix_recursion_calls"] += 1
        if n == 0:
            return IDENTITY
        even = self._prefix(n // 2, level + 1)
        if n % 2:
            return self.product(self.block_label(level, n - 1), even)
        return even

    def prefix(self, n):
        if not isinstance(n, int) or n < 0:
            raise ValueError("Prefix length must be a nonnegative integer")
        return self._prefix(n, 0)


class SuppliedPeriodicQuery:
    """A separately charged fast contract for an explicitly supplied period.

    This does not discover or construct a period of a new actual column.
    The endpoint permutation has exponent at most4; the ordered prefix series
    and its integer occupation counts do not inherit that finite exponent.
    """
    def __init__(self, period):
        if not period:
            raise ValueError("The supplied period must be nonempty")
        self.period = tuple(digit_labels(period))
        self.prefixes = prefix_actions(self.period)
        self.preparation_group_compositions = len(period)

    def prefix(self, n):
        if not isinstance(n, int) or n < 0:
            raise ValueError("Prefix length must be nonnegative")
        q, r = divmod(n, len(self.period))
        count, power = 0, IDENTITY
        for _ in range(q % 4):
            power = compose(self.prefixes[-1], power)
            count += 1
        result = compose(self.prefixes[r], power)
        return result, {"integer_input_bits": max(1, n.bit_length()),
                        "division_by_supplied_period_length": True,
                        "query_group_compositions": count + 1,
                        "preparation_group_compositions": self.preparation_group_compositions}


def cartier_contract(labels):
    """Literal even/odd reconstruction for an explicitly supplied group word."""
    q = prefix_actions(labels)
    paired = [compose(labels[i + 1], labels[i]) for i in range(0, len(labels) - 1, 2)]
    even = prefix_actions(paired)
    odd = [compose(labels[2 * k], even[k]) for k in range((len(labels) + 1) // 2)]
    assert even == q[::2]
    assert odd == q[1::2]
    # The finite Hadamard-selector formula; no convolution or hidden summation.
    for k, expected in enumerate(paired):
        selected = [g for g in GROUP
                    if sum(int(a == labels[2*k]) * int(b == labels[2*k+1])
                           for a in GROUP for b in GROUP if compose(b, a) == g)]
        assert selected == [expected]
    return len(paired)


def verify():
    root = Path(__file__).resolve().parents[2]
    saved = root / "experiments/rule30/p3-autonomous-profile-bound.json"
    rows = json.loads(saved.read_text())["verification"]["known_three_digit_zero_orbit"]
    actual = [[rows[t % 32][j] for t in range(1, 33)] for j in range(3)]
    virtual = [1] * 32
    assert actual[0] == [1, 2, 3, 0] * 8
    assert actual[1] == [1, 2, 1, 3, 0, 3, 0, 0] * 4
    # These checks consume only the already saved adjacent columns.
    assert serial_transduce(virtual) == actual[0]
    assert serial_transduce(actual[0]) == actual[1]
    assert serial_transduce(actual[1]) == actual[2]

    group_pairs = 0
    for a in GROUP:
        p = IDENTITY
        for _ in range(4):
            p = compose(a, p)
        assert p == IDENTITY
        for b in GROUP:
            assert compose(a, b) in GROUP
            assert matrix(compose(a, b)) == mmul(matrix(a), matrix(b))
            group_pairs += 1

    words = [[], [1], [0, 1], [1, 2], [0, 1, 2], [3, 0, 2, 1, 1], virtual, *actual]
    series_cases = concat_cases = pair_cases = incoming_cases = query_cases = 0
    query_records = []
    for word in words:
        labels = digit_labels(word)
        actions = prefix_actions(labels)
        pair_cases += cartier_contract(labels)
        for cut in range(len(word) + 1):
            left, right = prefix_actions(labels[:cut]), prefix_actions(labels[cut:])
            # A_uv=A_u+z^|u| A_v R_u, checked coefficient by coefficient.
            joined = left[1:] + [compose(g, left[-1]) for g in right[1:]]
            assert joined == actions[1:]
            concat_cases += 1
        for incoming in range(4):
            output = serial_transduce(word, incoming)
            assert output == [apply(g, incoming) for g in actions[1:]]
            # Q=I+z sum M_d(E_d Hadamard Q), through all finite coefficients.
            q = [IDENTITY_MATRIX]
            for index in range(len(word)):
                rhs = ZERO_MATRIX
                for d in range(4):
                    selector = int(apply(actions[index + 1], incoming) == d)
                    if selector:
                        rhs = madd(rhs, mmul(matrix(LETTERS[d]), q[index]))
                q.append(rhs)
            expected = prefix_actions(digit_labels(output))
            assert q == [matrix(g) for g in expected]
            incoming_cases += 1
        for n in range(len(word) + 1):
            query = CartierQuery(lambda g, i, labels=labels: int(labels[i] == g))
            result = query.prefix(n)
            assert result == actions[n]
            assert query.stats["leaf_labels"] == n
            assert query.stats["selector_coefficient_calls"] == 8 * n
            assert query.stats["group_compositions"] == n
            query_cases += 1
            if n == len(word):
                query_records.append({"length": n, **query.stats})
        series_cases += 1

    # Minimal actual Cauchy-substitution falsifier: virtual11 -> actual12.
    assert serial_transduce([1, 1]) == [1, 2]
    b, c = matrix(LETTERS[1]), matrix(LETTERS[2])
    wrong = madd(mmul(b, b), c)
    right = mmul(c, b)
    assert wrong != right
    assert [sum(wrong[i][j] for i in range(4)) for j in range(4)] == [2] * 4
    assert [sum(right[i][j] for i in range(4)) for j in range(4)] == [1] * 4

    first = occupation(virtual)
    second = occupation(actual[1])
    assert first == second == (((8,) * 4,) * 4, IDENTITY)
    outputs = occupation(actual[0]), occupation(actual[2])
    assert outputs[0][1] == IDENTITY
    assert outputs[1][1] == (1, 2)
    assert outputs[0] != outputs[1]

    periodic_cases = 0
    for period in ([1], [0, 1, 2], [1, 2, 1, 3, 0, 3, 0, 0]):
        evaluator = SuppliedPeriodicQuery(period)
        explicit = prefix_actions(digit_labels(period * 5))
        for n, expected in enumerate(explicit):
            result, stats = evaluator.prefix(n)
            assert result == expected
            assert stats["query_group_compositions"] <= 4
            periodic_cases += 1
    huge = (1 << 80) + 123
    periodic = SuppliedPeriodicQuery([1])
    result, huge_stats = periodic.prefix(huge)
    assert result == (1, huge % 4)
    assert huge_stats["integer_input_bits"] == 81

    return {"D8_complete_multiplication_cases": group_pairs,
            "supplied_series_cases": series_cases,
            "concatenation_cut_cases": concat_cases,
            "Cartier_paired_selector_positions": pair_cases,
            "all_incoming_Hadamard_equation_cases": incoming_cases,
            "paid_Cartier_prefix_queries": query_cases,
            "Cartier_query_work_by_supplied_word": query_records,
            "supplied_period_prefix_controls": periodic_cases,
            "huge_supplied_period_query": {"period": [1], "prefix_length": str(huge),
                                             "result": result, **huge_stats},
            "integer_occupation_closure_failure": {
                "common_length": 32, "common_incoming_digit": 0,
                "common_time_phase": "time1 is odd",
                "input_words": [virtual, actual[1]],
                "common_complete_integer_occupation_matrix": first[0],
                "common_endpoint_permutation": list(range(4)),
                "output_words": [actual[0], actual[2]],
                "unequal_output_occupation_matrices": [x[0] for x in outputs],
                "unequal_output_endpoint_permutations": [[apply(x[1], s) for s in range(4)] for x in outputs],
                "virtual_input_is_boundary_not_interior_column": True,
                "does_not_cover_additional_input_histograms_or_richer_annotations": True},
            "ordinary_rational_inverse_failure": {
                "virtual_driver": [1, 1], "actual_next_column_word": [1, 2],
                "wrong_second_coefficient_B_squared_plus_C": wrong,
                "correct_second_coefficient_C_times_B": right,
                "minimal_positive_prefix_length": 2},
            "all_length_scope": {
                "ordered_polynomial_closure_exact": True,
                "Cartier_halves_supplied_prefix_length_exactly": True,
                "plain_coefficient_oracle_query_uses_N_leaves": True,
                "new_across_column_compressed_construction_proved": False,
                "sublinear_marked_query_proved": False}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-prefix-occupation-series.md"
    sources = [here, report, here.with_name("p3-autonomous-profile-bound.json")]
    result = {"schema": "rule30.p3-prefix-occupation-series.v1", "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sources}}
    here.with_name("p3-prefix-occupation-series.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "integer_occupation_closure_refuted": True,
                      "ordered_Cartier_query_verified": True, "new_P3_cost_bound": False}))


if __name__ == "__main__":
    main()
