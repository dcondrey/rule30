from __future__ import annotations

import hashlib
import json
import sys
from collections import deque
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "experiments/rule30"))
from period3_011_zero_tail_dual import generator_action, word_action
from period3_signature import signature
from left_guard import left_block
from origin_defects import driven, full_history

BAD = frozenset(((0, 0, 1), (0, 1, 0), (0, 1, 1), (0, 1, 2),
                 (1, 0, 1), (1, 1, 0), (1, 1, 1), (1, 1, 2),
                 (2, 0, 1), (2, 1, 1), (2, 2, 0)))
PREFIXES = ((2, 0, 0, 0), (2, 0, 0, 2))
BLOCKS = (0, 15)


def phi(word):
    padded = tuple(word) + (0, 0)
    return sum(padded[i:i+3] in BAD for i in range(len(padded)-2))


def dual(word):
    for d, block in enumerate(BLOCKS):
        q, section = word_action(word, block, 4)
        if q == 0:
            following = PREFIXES[d] + section
            while following and following[-1] == 0:
                following = following[:-1]
            return d, following
    return None


def edge(state, a):
    q1, q2, i1, i2, o1, o2 = state
    next_q1, b = generator_action(a, q1, 4)
    next_q2, _ = generator_action(b, q2, 4)
    target = (next_q1, next_q2, i2, a, o2, b)
    weight = int((o1, o2, b) in BAD) - int((i1, i2, a) in BAD)
    return target, weight, b


def padding(state):
    total = 0
    for _ in range(2):
        state, weight, _ = edge(state, 0)
        total += weight
    return total


def graph(first, second):
    q2, _ = word_action(PREFIXES[first], BLOCKS[second], 4)
    initial = (BLOCKS[first], q2, 3, 3, *PREFIXES[first][-2:])
    queue, states, edges = deque([initial]), {initial}, {}
    reverse = {}
    while queue:
        source = queue.popleft()
        outgoing = [edge(source, a) for a in range(3)]
        edges[source] = outgoing
        for target, weight, b in outgoing:
            reverse.setdefault(target, []).append(source)
            if target not in states:
                states.add(target)
                queue.append(target)
    terminals = {state for state in states if state[:2] == (0, 0)}
    live, queue = set(terminals), deque(terminals)
    while queue:
        target = queue.popleft()
        for source in reverse.get(target, ()):
            if source not in live:
                live.add(source)
                queue.append(source)
    return initial, edges, live, terminals


def certify(first, second):
    initial, edges, live, terminals = graph(first, second)
    if initial not in live:
        return {"first": first, "second": second, "empty": True, "potential": []}, None
    distance, predecessor, depth = {initial: 0}, {}, {initial: 0}
    queue, queued = deque([initial]), {initial}
    while queue:
        source = queue.popleft()
        queued.remove(source)
        for a, (target, weight, b) in enumerate(edges[source]):
            if target not in live:
                continue
            candidate = distance[source] + weight
            if candidate > distance.get(target, -10**9):
                distance[target] = candidate
                predecessor[target] = (source, a, weight)
                depth[target] = depth[source] + 1
                if depth[target] >= len(live):
                    node = target
                    for _ in live:
                        node = predecessor[node][0]
                    start, cycle = node, []
                    while True:
                        source, letter, cost = predecessor[node]
                        cycle.append((source, letter, node, cost))
                        node = source
                        if node == start:
                            break
                    cycle.reverse()
                    assert sum(e[-1] for e in cycle) > 0
                    return {"first": first, "second": second, "empty": False,
                            "positive_cycle": cycle, "live_states": len(live)}, None
                if target not in queued:
                    queued.add(target)
                    queue.append(target)
    assert set(distance) == live and distance[initial] == 0
    assert all(distance[target] >= distance[source] + weight
               for source in live for target, weight, b in edges[source] if target in live)
    maximum = max(distance[state] + padding(state) for state in terminals)
    receipt = {"first": first, "second": second, "empty": False,
               "reachable_states": len(edges), "live_states": len(live),
               "terminal_states": len(terminals), "max_rank_difference": maximum,
               "potential": [[list(state), distance[state]] for state in sorted(live)]}
    if maximum > 0:
        target = next(state for state in terminals if distance[state] + padding(state) == maximum)
        letters = []
        while target != initial:
            source, a, weight = predecessor[target]
            letters.append(a)
            target = source
        letters.reverse()
        first_step = dual(tuple(letters))
        assert first_step is not None and dual(first_step[1]) is not None
        assert phi(first_step[1]) - phi(tuple(letters)) == maximum
        receipt["positive_path_word"] = letters
        return receipt, None
    model = {"initial": initial, "edges": edges, "live": live,
             "terminals": terminals, "distance": distance}
    return receipt, model


def tight(model, state, a):
    target, weight, emitted = model["edges"][state][a]
    if target not in model["live"] or model["distance"][target] != model["distance"][state] + weight:
        return None
    return target, emitted


def terminal_flat(model, state):
    return state in model["terminals"] and model["distance"][state] + padding(state) == 0


def positive_flat(model):
    initial = (model["initial"], False)
    reached, queue = {initial}, deque([initial])
    terminals = []
    while queue:
        state, seen_bad = queue.popleft()
        input_pad = (state[2], state[3], 0) in BAD or (state[3], 0, 0) in BAD
        if (state[0] == 0 and state[3] != 0 and (seen_bad or input_pad)
                and model["distance"][state] + padding(state) == 0):
            terminals.append((state, seen_bad))
        for a in range(3):
            following = tight(model, state, a)
            if following is not None:
                target = (following[0], seen_bad or state[2:4] + (a,) in BAD)
                if target not in reached:
                    reached.add(target)
                    queue.append(target)
    return {"empty": not terminals, "second_branch": 0,
            "reachable_augmented_states": [[list(state), flag] for state, flag in sorted(reached)],
            "terminals": [[list(state), flag] for state, flag in terminals]}


def flat_branch(branches, models, cap=250000):
    prefix, initial, selected = (), [], []
    for i in range(len(branches)-1):
        model = models[(branches[i], branches[i+1])]
        if model is None:
            return {"branches": branches, "empty": True, "states": [], "prefix_rejected": True}
        state = model["initial"]
        for a in prefix:
            step = tight(model, state, a)
            if step is None:
                return {"branches": branches, "empty": True, "states": [], "prefix_rejected": True}
            state, _ = step
        initial.append(state)
        selected.append(model)
        _, section = word_action(prefix, BLOCKS[branches[i]], 4)
        prefix = PREFIXES[branches[i]] + section
    initial = tuple(initial)
    assert all(initial[i][1] == initial[i+1][0] and initial[i][4:] == initial[i+1][2:4]
               for i in range(len(initial)-1))
    queue, reached, predecessor = deque([initial]), {initial}, {}
    while queue:
        states = queue.popleft()
        if all(terminal_flat(model, state) for model, state in zip(selected, states)):
            word, target = [], states
            while target != initial:
                target, a = predecessor[target]
                word.append(a)
            word.reverse()
            original, chain = tuple(word), [tuple(word)]
            for d in branches:
                step = dual(chain[-1])
                assert step is not None and step[0] == d
                chain.append(step[1])
            assert len({phi(word) for word in chain[:-1]}) == 1
            left = [signature(tuple(reversed(original)))]
            for d, word in zip(branches, chain):
                assert left[-1] & 15 in (0, 15) and left[-1] & 1 == d
                left.extend(left_block(left[-1])[1:])
            assert [signature(tuple(reversed(word))) for word in chain] == left[::4]
            paired = None
            for seed in range(512):
                if seed & 3:
                    right = driven(seed, 4*len(branches))
                    if [row & 1 for row in right[:-1:4]] == list(branches):
                        width = left[0].bit_length()
                        initial = sum(((left[0] >> i) & 1) << (width-1-i) for i in range(width))
                        initial |= seed << (width+1)
                        full = full_history(initial, 4*len(branches))
                        assert all((row >> (width+t) & 1) == ((12 >> (t % 4)) & 1)
                                   for t, row in enumerate(full))
                        paired = {"right_seed": seed, "right_rows_hex": [hex(row) for row in right],
                                  "initial_low_position": -width, "full_rows_hex": [hex(row) for row in full],
                                  "center_matches_through": 4*len(branches), "singleton_origin": False,
                                  "infinite_center_compatibility": False}
                        break
            return {"branches": branches, "empty": False, "word": list(original),
                    "word_chain": [list(word) for word in chain],
                    "rank_chain": [phi(word) for word in chain], "reached_states": len(reached),
                    "complete_left_rows_hex": [hex(row) for row in left], "paired_control": paired}
        for a in range(3):
            emitted, following = a, []
            for model, state in zip(selected, states):
                step = tight(model, state, emitted)
                if step is None:
                    break
                next_state, emitted = step
                following.append(next_state)
            if len(following) != len(states):
                continue
            target = tuple(following)
            if target not in reached:
                if len(reached) >= cap:
                    return {"branches": branches, "empty": None, "state_cap": cap,
                            "reached_states": len(reached), "computation_complete": False}
                reached.add(target)
                predecessor[target] = (states, a)
                queue.append(target)
    return {"branches": branches, "empty": True, "prefix_rejected": False,
            "initial": [list(state) for state in initial],
            "states": [[list(state) for state in row] for row in sorted(reached)]}


def main():
    certificates, models = [], {}
    for first, second in product(range(2), repeat=2):
        receipt, model = certify(first, second)
        certificates.append(receipt)
        models[(first, second)] = model
        print(json.dumps({key: value for key, value in receipt.items() if key != "potential"}), flush=True)
    nonincrease = all(model is not None for model in models.values())
    strictness = [dict(first_branch=d, **positive_flat(models[(d, 0)])) for d in range(2)] if nonincrease else []
    attempts = []
    change_cases = []
    if nonincrease:
        for N in range(2, 9):
            cases, witness, incomplete = [], None, False
            for branches in product(range(2), repeat=N):
                case = flat_branch(branches, models)
                cases.append(case)
                if case["empty"] is False:
                    witness = case
                    break
                if case["empty"] is None:
                    incomplete = True
                    break
            result = {"macros": N, "all_branch_cases_empty": witness is None and not incomplete,
                      "computation_complete": not incomplete, "cases": cases}
            attempts.append(result)
            print(json.dumps({"flat_macros": N, "all_branch_cases_empty": result["all_branch_cases_empty"],
                              "computation_complete": not incomplete, "witness": witness}), flush=True)
            if witness is None:
                break
        for branches in ((0, 1, 0), (0, 1, 1), (1, 0, 0), (1, 0, 1)):
            case = flat_branch(branches, models)
            change_cases.append(case)
            print(json.dumps({"flat_change_branches": branches, "empty": case["empty"],
                              "reached_states": len(case.get("states", ())),
                              "word": case.get("word"), "rank_chain": case.get("rank_chain"),
                              "complete": case["empty"] is not None}), flush=True)
    sources = [Path(__file__), HERE / "left_guard.py", HERE / "origin_defects.py", HERE / "PREREGISTRATION.md",
               ROOT / "experiments/rule30/period3_signature.py",
               ROOT / "experiments/rule30/period3_011_zero_tail_dual.py"]
    data = {"bad_factors": [list(factor) for factor in sorted(BAD)],
            "pair_certificates": certificates, "nonincrease_certificate_found": nonincrease,
            "positive_flat_certificates": strictness,
            "flat_composition_attempts": attempts,
            "flat_change_cases": change_cases,
            "all_onset_exclusion_proved": False, "representatives_closed": [],
            "all_finite_left_mortality_proved": False,
            "scope": "Candidate universal nonincrease and exact flat-language progress tests; independent verification required",
            "source_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in sources}}
    (HERE / "left_rank.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
