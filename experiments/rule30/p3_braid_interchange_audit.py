"""Exact scope audit of pointwise braid lifts and D8 temporal interchanges.

No hidden-state sets are enumerated. The hidden-lift exclusion is proved from
one visible pair and surjectivity; finite controls certify its four-symbol data.
Actual context is read from the existing32x3 orbit, not regenerated.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

GROUP = tuple((sign, offset) for sign in (1, -1) for offset in range(4))
IDENTITY = (1, 0)
M = ((-1, 0), (1, 1), (-1, 3), (-1, 3))


def act(g, x):
    return (g[0] * x + g[1]) % 4


def compose(after, before):
    return after[0] * before[0], (after[0] * before[1] + after[1]) % 4


def inverse(g):
    return g[0], (-g[0] * g[1]) % 4


def permutation(g):
    return tuple(act(g, x) for x in range(4))


def hurwitz(first, second):
    return second, compose(compose(second, first), inverse(second))


def scan_actions(actions, incoming=0):
    state, output = incoming, []
    for g in actions:
        state = act(g, state)
        output.append(state)
    return output


def physical_scan(word, incoming=0):
    """Independent arithmetic physical column rule."""
    state, output = incoming, []
    for d in word:
        if d == 0:
            state = -state % 4
        elif d == 1:
            state = (state + 1) % 4
        elif d in (2, 3):
            state = 3 - state
        else:
            raise ValueError("Expected a physical digit")
        output.append(state)
    return output


def verify():
    local_permutations = []
    for d in range(4):
        p = permutation(M[d])
        assert sorted(p) == list(range(4))
        assert p == tuple(physical_scan([d], x)[0] for x in range(4))
        local_permutations.append(p)
    assert permutation(IDENTITY) not in local_permutations

    # Necessary first-coordinate identity for ANY hidden completion. For
    # visible first inputs a,b, d is the visible second output of R(x,y).
    # Surjectivity requires this permutation identity for all four c.
    table = []
    coordinate_checks = candidate_checks = 0
    for a in range(4):
        for b in range(4):
            emitted = act(M[a], b)
            needed = compose(inverse(M[emitted]), compose(M[a], M[b]))
            values = []
            for c in range(4):
                rhs = act(M[a], act(M[b], c))
                assert act(M[emitted], act(needed, c)) == rhs
                values.append(act(needed, c))
                coordinate_checks += 1
            allowed, rejected = [], []
            for d in range(4):
                witness = next((c for c in range(4)
                                if act(M[emitted], act(M[d], c))
                                != act(M[a], act(M[b], c))), None)
                if witness is None:
                    allowed.append(d)
                else:
                    rejected.append({"visible_second_output": d,
                                     "distinguishing_third_input": witness,
                                     "left_first_output": act(M[emitted], act(M[d], witness)),
                                     "right_first_output": act(M[a], act(M[b], witness))})
                candidate_checks += 1
            table.append({"a": a, "b": b, "visible_first_output": emitted,
                          "required_second_output_action": values,
                          "allowed_visible_second_outputs": allowed, "rejections": rejected})
    decisive = next(row for row in table if row["a"] == 0 and row["b"] == 1)
    assert decisive["visible_first_output"] == 3
    assert decisive["required_second_output_action"] == list(range(4))
    assert decisive["allowed_visible_second_outputs"] == []
    assert compose(M[0], M[1]) == M[3]

    hurwitz_controls = 0
    for first in GROUP:
        for second in GROUP:
            new_first, new_second = hurwitz(first, second)
            assert new_first in GROUP and new_second in GROUP
            assert compose(new_second, new_first) == compose(second, first)
            for incoming in range(4):
                assert act(new_second, act(new_first, incoming)) == act(second, act(first, incoming))
                hurwitz_controls += 1

    # The real initial driver pair1,2 exits the physical driver family under
    # the true group-valued interchange.
    swapped = hurwitz(M[1], M[2])
    assert swapped == (M[2], (1, 3))
    assert swapped[1] not in M
    assert scan_actions([M[1], M[2]]) == [1, 2]
    assert scan_actions(swapped) == [3, 2]

    # Four chronological columns: virtual boundary plus three saved actual
    # columns. Only eight already saved time positions are inspected.
    root = Path(__file__).resolve().parents[2]
    source = root / "experiments/rule30/p3-autonomous-profile-bound.json"
    saved = json.loads(source.read_text())["verification"]["known_three_digit_zero_orbit"]
    length = 8
    columns = [[1] * length] + [[saved[t][j] for t in range(1, length + 1)]
                               for j in range(3)]
    for j in range(3):
        assert physical_scan(columns[j]) == columns[j + 1]
    actions = [M[d] for d in columns[1]]
    modified_actions = list(swapped) + actions[2:]
    modified_middle = scan_actions(modified_actions)
    assert modified_middle[0] == 3
    assert modified_middle[1:] == columns[2][1:]
    modified_next = physical_scan(modified_middle)
    assert modified_next == [(x + 2) % 4 for x in columns[3]]

    high_flip_controls = 0
    for d in range(4):
        for x in range(4):
            assert act(M[d], (x + 2) % 4) == (act(M[d], x) + 2) % 4
            high_flip_controls += 1

    # Any driver-independent boundary gauge would equate the same left side
    # for drivers0,1 while its right side differs under an injective exit map.
    assert M[2] == M[3] and M[0] != M[1]
    assert act(M[0], 0) == 0 and act(M[1], 0) == 1

    return {"physical_action_table": local_permutations,
            "visible_pair_coordinate_identity_checks": coordinate_checks,
            "visible_second_output_candidate_checks": candidate_checks,
            "complete_visible_pair_table": table,
            "decisive_pair_0_1": decisive,
            "Hurwitz_all_incoming_endpoint_checks": hurwitz_controls,
            "actual_initial_pair": {
                "physical_drivers": [1, 2], "incoming": 0,
                "original_outputs": [1, 2], "Hurwitz_group_drivers": swapped,
                "modified_outputs": [3, 2], "second_group_driver_is_physical": False},
            "saved_actual_four_column_control": {
                "times": list(range(1, length + 1)),
                "column_labels": ["virtual", 0, 1, 2], "original_columns": columns,
                "modified_column1": modified_middle, "modified_column2": modified_next,
                "columns_are_not_claimed_two_actual_seed_trajectories": True},
            "high_flip_commutation_controls": high_flip_controls,
            "all_length_theorems": {
                "hidden_set_may_be_infinite": True,
                "projection_required_surjective": True,
                "fixed_visible_first_output": "pi(R(s,t)_1)=M_pi(s)(pi(t))",
                "no_Yang_Baxter_completion_with_that_first_output": True,
                "bijection_of_R_not_required_for_exclusion": True,
                "Hurwitz_endpoint_swap_satisfies_Yang_Baxter": True,
                "actual_context_next_column_high_flip_persists_all_later_times": True,
                "driver_independent_invertible_gauge_impossible": True,
                "excludes_other_integrable_encodings": False,
                "sublinear_P3_algorithm_proved": False}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-braid-interchange-audit.md"
    sources = [here, report, here.with_name("p3-autonomous-profile-bound.json")]
    result = {"schema": "rule30.p3-braid-interchange-audit.v1", "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in sources}}
    here.with_name("p3-braid-interchange-audit.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "hidden_pointwise_first_output_YB_lift_excluded": True,
                      "actual_persistent_Hurwitz_trace_defect_verified": True,
                      "new_P3_query_bound": False}))


if __name__ == "__main__":
    main()
