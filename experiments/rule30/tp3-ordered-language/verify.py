#!/usr/bin/env python3
"""Independent finite controls for the all-length residual branch theorem."""

from collections import deque
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
from period3_011_zero_tail_dual import generator_action, word_action, zero_transition

FLIP = (0, 1, 1)
SECTION = ((0, 2), (2, 0), (2, 1))
PREFIX = ((2, 0, 0), (2, 0, 2))
BLOCKS = ((0,), (2, 0))


def permutations(max_depth):
    levels = [((0,), (0,), (0,))]
    for depth in range(1, max_depth + 1):
        previous = levels[-1]
        rows = []
        for generator in range(3):
            row = tuple(
                ((value & 1) ^ FLIP[generator])
                + 2 * previous[SECTION[generator][value & 1]][value >> 1]
                for value in range(1 << depth)
            )
            assert sorted(row) == list(range(1 << depth))
            rows.append(row)
        levels.append(tuple(rows))
    return levels


def action(level, w, value):
    for generator in w:
        value = level[generator][value]
    return value


def code(level, branches, tail=0):
    mask = len(level[0]) - 1
    value = tail
    for branch in reversed(branches):
        value = ((7 if branch else 0) + 8 * action(level, PREFIX[branch], value)) & mask
    return value


def construct(level, branches, tail=0):
    target = code(level, branches, tail)
    start = action(level, PREFIX[0], target)
    queue = deque([start])
    previous = {start: None}
    used = {}
    while 0 not in previous:
        assert queue
        state = queue.popleft()
        for index, block in enumerate(BLOCKS):
            following = action(level, block, state)
            if following not in previous:
                previous[following] = state
                used[following] = index
                queue.append(following)
    pieces = []
    state = 0
    while previous[state] is not None:
        pieces.append(BLOCKS[used[state]])
        state = previous[state]
    w = PREFIX[0] + sum(reversed(pieces), ())
    assert len(pieces) <= len(level[0]) - 1
    assert len(w) <= 2 * len(level[0]) + 1
    assert action(level, w, target) == 0
    return w, target


def residual(w):
    return all(w[i:i + 2] not in ((0, 1), (1, 1)) for i in range(len(w) - 1)) and all(
        w[i:i + 3] != (2, 2, 0) for i in range(len(w) - 2)
    )


def normalized(w):
    end = len(w)
    while end and w[end - 1] == 0:
        end -= 1
    return w[:end]


def has_history(w, branches):
    for branch in branches:
        following = zero_transition(w)
        if following is None or following[0] != branch:
            return False
        w = following[1]
    return True


def verify_absorption(levels):
    certificate = json.loads((HERE / "absorption-certificate.json").read_text())
    sigma = certificate["sigma"]
    transitions = certificate["language_transitions"]
    assert sigma == [1, 1, 1, 1, 3, 2, 2, 2]
    assert transitions == {"1": [1, None, 2], "2": [1, 1, 3], "3": [None, 1, 3]}
    edges = certificate["edges"]
    assert {(edge["source"], edge["input"]) for edge in edges} == set(product(range(8), range(3)))
    assert len(edges) == 24
    following = [[] for _ in range(8)]
    for edge in edges:
        q, generator, target, emitted = (edge[key] for key in ("source", "input", "target", "emission"))
        assert target == levels[3][generator][q]
        section_candidates = [
            section for section in range(3)
            if all(levels[6][generator][q + 8 * tail] == target + 8 * levels[3][section][tail]
                   for tail in range(8))
        ]
        assert section_candidates == [emitted]
        assert transitions[str(sigma[q])][emitted] == sigma[target]
        assert emitted == (0 if target < 2 else 1 if target < 4 else 2)
        following[q].append(target)
    counts = []
    for branch, start in enumerate(certificate["starts"]):
        assert start["branch"] == branch and start["action_state"] == (0 if branch == 0 else 7)
        assert tuple(map(int, start["prefix"])) == PREFIX[branch]
        language_state = 2
        for symbol in PREFIX[branch][1:]:
            language_state = transitions[str(language_state)][symbol]
        assert language_state == start["language_state"] == sigma[start["action_state"]]
        reached = {start["action_state"]}
        queue = deque(reached)
        while queue:
            q = queue.popleft()
            for target in following[q]:
                if target not in reached:
                    reached.add(target)
                    queue.append(target)
        assert reached == set(range(8))
        counts.append(len(reached))
    assert transitions["2"][2] != 2
    assert certificate["starts"][1]["language_state"] != sigma[0]
    for length in range(6):
        w = (0,) * length
        result = zero_transition(w)
        assert result == (0, PREFIX[0] + w)
        assert normalized(result[1]) == (2,)
        assert zero_transition(result[1]) is None
    assert residual((2, 0, 0, 2)) and normalized((2, 0, 0, 2)) == (2, 0, 0, 2)
    return {
        "complete_action_edges": len(edges),
        "reachable_states_per_branch": counts,
        "level_six_section_checks": len(edges) * 8,
        "wrong_language_state_and_prefix_controls": "pass",
        "all_zero_input_and_empty_word_controls": 6,
    }


def main():
    levels = permutations(12)
    absorption = verify_absorption(levels)
    generator_checks = 0
    for depth in range(1, 8):
        for generator, row in enumerate(levels[depth]):
            for value, expected in enumerate(row):
                assert generator_action(generator, value, depth)[0] == expected
                generator_checks += 1

    level_controls = []
    for depth in range(1, 9):
        level = levels[depth]
        reached = {0}
        queue = deque([0])
        while queue:
            state = queue.popleft()
            for block in BLOCKS:
                following = action(level, block, state)
                if following not in reached:
                    reached.add(following)
                    queue.append(following)
        assert len(reached) == 1 << depth
        vertex = 1 << (depth - 1)
        assert level[0][vertex] == vertex
        assert levels[depth + 1][0][vertex] == vertex + (1 << depth)
        assert levels[depth + 1][0][vertex + (1 << depth)] == vertex
        assert generator_action(0, vertex, depth)[1] == 2
        level_controls.append({"depth": depth, "reachable_vertices": len(reached)})

    coding_controls = 0
    unconditional_image_controls = 0
    normalized_image_controls = 0
    for size in range(6):
        for w in product(range(3), repeat=size):
            for branch, start in enumerate((0, 7)):
                _terminal, section = word_action(w, start)
                image = PREFIX[branch] + section
                assert residual(image) and image[:3] == PREFIX[branch]
                unconditional_image_controls += 1
            result = zero_transition(w)
            if any(w) and result is not None:
                image = normalized(result[1])
                assert residual(image) and image[:3] in PREFIX
                normalized_image_controls += 1
            for horizon in range(3):
                level = levels[3 * horizon]
                for branches in product(range(2), repeat=horizon):
                    value = code(level, branches)
                    assert (action(level, w, value) == 0) == has_history(w, branches)
                    coding_controls += 1

    witnesses = []
    witnesses_by_branch = {}
    for horizon in range(4):
        for branches in product(range(2), repeat=horizon):
            level = levels[3 * horizon]
            w, value = construct(level, branches)
            assert w[:3] == PREFIX[0] and residual(w)
            assert word_action(w, value, 3 * horizon)[0] == 0
            assert has_history(w, branches)
            current = w
            for step in range(horizon + 1):
                assert residual(current) and current[:3] in PREFIX
                if horizon:
                    normal = normalized(current)
                    assert residual(normal) and normal[:3] in PREFIX
                if step < horizon:
                    current = zero_transition(current)[1]
            witnesses_by_branch[branches] = w
            extended = branches + (0,)
            ew, ev = construct(levels[3 * len(extended)], extended)
            assert has_history(ew, extended)
            current = ew
            for step in range(horizon + 1):
                assert residual(current) and current[:3] in PREFIX
                normal = normalized(current)
                assert residual(normal) and normal[:3] in PREFIX
                assert zero_transition(normal) is not None
                if step < horizon:
                    raw_result = zero_transition(current)
                    normal_result = zero_transition(normal)
                    assert raw_result[0] == normal_result[0] == branches[step]
                    assert normalized(raw_result[1]) == normalized(normal_result[1])
                    current = raw_result[1]
            witnesses.append({
                "branches": "".join(map(str, branches)),
                "coding_input": value,
                "word": "".join(map(str, w)),
                "word_length": len(w),
                "universal_length_bound": 2 * 8 ** horizon + 1,
                "residual_extension_word": "".join(map(str, ew)),
                "residual_extension_coding_input": ev,
            })

    w01 = witnesses_by_branch[(0, 1)]
    assert has_history(w01, (0, 1))
    assert not has_history(w01, (1, 0))
    assert action(levels[6], w01, code(levels[6], (1, 0))) != 0
    assert all(not residual(tuple(map(int, w))) for w in ("20001", "200211", "200220"))

    stopping_cases = [(branches, 1) for horizon in range(4) for branches in product(range(2), repeat=horizon)]
    stopping_cases += [((1,), tail) for tail in range(2, 7)]
    stopping_cases += [((), tail) for tail in range(2, 7)]
    finite_lifetime_witnesses = []
    for branches, tail in stopping_cases:
        horizon = len(branches)
        level = levels[3 * (horizon + 1)]
        w, value = construct(level, branches, tail)
        assert w[:3] == PREFIX[0] and residual(w)
        assert word_action(w, value, 3 * (horizon + 1))[0] == 0
        current = w
        for branch in branches:
            assert residual(current) and current[:3] in PREFIX
            result = zero_transition(current)
            assert result is not None and result[0] == branch
            current = result[1]
        assert word_action(current, tail, 3)[0] == 0
        assert zero_transition(current) is None
        assert residual(current) and current[:3] in PREFIX
        if horizon:
            normal = normalized(current)
            assert residual(normal) and normal[:3] in PREFIX
            assert zero_transition(normal) is None
        restricted_length = horizon
        finite_lifetime_witnesses.append({
            "branches": "".join(map(str, branches)),
            "terminal_zero_preimage": tail,
            "word": "".join(map(str, w)),
            "word_length": len(w),
            "universal_length_bound": 2 * 8 ** (horizon + 1) + 1,
            "raw_lifetime": horizon,
            "residual_restricted_lifetime": restricted_length,
            "last_raw_word_is_residual": residual(current),
        })
    for branches, tail in (((0, 1), 0), ((1, 0), 7)):
        w, _ = construct(levels[9], branches, tail)
        assert has_history(w, branches + (int(tail == 7),))

    files = [HERE / "RESULTS.md", HERE / "SCOPE.md", Path(__file__), HERE / "absorption-certificate.json", HERE.parent / "period3_011_zero_tail_dual.py"]
    report = {
        "status": "pass",
        "proof_scope": "complete finite absorption certificate, written immediate mortality reduction, all-level transitivity and all-horizon branch universality",
        "unconditional_absorption_certificate": absorption,
        "arbitrary_word_prefixed_section_controls": unconditional_image_controls,
        "accepted_nonzero_normalized_image_controls": normalized_image_controls,
        "independent_generator_permutation_controls": generator_checks,
        "positive_block_transitivity_and_child_swap": level_controls,
        "arbitrary_word_coding_equivalence_controls": coding_controls,
        "prescribed_branch_witnesses": witnesses,
        "exact_finite_lifetime_witnesses": finite_lifetime_witnesses,
        "reversed_composition_negative_control": "pass",
        "forbidden_factor_negative_controls": "pass",
        "allowed_terminal_digit_continues_control": "pass",
        "source_sha256": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in files},
    }
    (HERE / "verification.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key not in ("prescribed_branch_witnesses", "exact_finite_lifetime_witnesses", "source_sha256")}, indent=2))
    print(f"explicit witnesses checked: {len(witnesses)}")
    print(f"exact finite-lifetime witnesses checked: {len(finite_lifetime_witnesses)}")


if __name__ == "__main__":
    main()
