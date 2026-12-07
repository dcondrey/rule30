from __future__ import annotations

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

from coupled_birth_rank import cones
from coupled_image_rank import image_domain
from finite_bridge import block
from first_image_rank import graph as image_graph
from front_word_rank import front_graph, recognizer
from left_rank import PREFIXES, dual, generator_action, phi, word_action
from second_image_rank import reverse_machine
from second_origin_image import machine as second_machine, member
from third_guard_rank import augment

HERE = Path(__file__).resolve().parent


def check_word(word, f, s, p, values):
    word = tuple(word)
    _, pred, controls = image_domain(cones())
    if (s, p) not in controls or f not in pred[s]:
        raise ValueError("unlawful control case")
    if word[:4] != PREFIXES[f] or phi(word) or not word or word[-1] == 0:
        raise ValueError("word fails prefix or grammar")
    if not member(second_machine(), tuple(reversed(word))):
        raise ValueError("word fails second-origin membership")
    front, state = recognizer(1), None
    state = front["initial"]
    for a in word:
        state = front["edges"][state][a]
    if not front["accepting"][state]:
        raise ValueError("word fails clock-one membership")
    first = dual(word)
    second = None if first is None else dual(first[1])
    third = None if second is None else dual(second[1])
    expected = (s & 1, p & 1, block(p & 31) & 1)
    if third is None or (first[0], second[0], third[0]) != expected:
        raise ValueError("word fails the three guards")

    def rank(control, letters):
        total, q = values["offset", control], 15 * (control & 1)
        for a in letters:
            total += values.get(("weight", control, q, a), Fraction(0))
            q, _ = generator_action(a, q, 4)
        if q:
            raise ValueError("rank scan did not terminate at zero")
        return total

    return rank(p, first[1]) - rank(s, word)


def deterministic_geometry(f, d, e, g):
    full = augment(front_graph(image_graph(f, d, e, reverse_machine()), recognizer(1), f), f, d, e, g)
    states = sorted(full["live"])
    ids = {state: i for i, state in enumerate(states)}
    return {"states": states,
            "edges": [[(ids[t], a, b) for t, a, b in full["edges"][state] if t in ids]
                      for state in states],
            "starts": [] if full["empty"] else [ids[full["start"]]],
            "terminals": [ids[t] for t in full["terminals"]],
            "prefix": [(source, a, b) for source, a, target, b in full["prefix_edges"]]}


def origin_nfa():
    machine = reverse_machine()
    closures = []
    for initial in range(len(machine["states"])):
        reached, todo = {initial}, [initial]
        while todo:
            for a, target in machine["edges"][todo.pop()]:
                if a == -1 and target not in reached:
                    reached.add(target)
                    todo.append(target)
        closures.append(reached)
    transitions = {}
    for source, closure in enumerate(closures):
        for a in range(3):
            transitions[source, a] = tuple(sorted({
                target for state in closure for b, following in machine["edges"][state]
                if b == a for target in closures[following]
            }))
    return closures[machine["initial"]], machine["terminal"], transitions


def geometry(f, d, e, g, residue=1, first_word_only=False):
    initial_origin, final_origin, origin_edges = origin_nfa()
    front = recognizer(residue)
    q2, section = word_action(PREFIXES[d], 15 * e, 4)
    q3, _ = word_action(PREFIXES[e] + section, 15 * g, 4)
    initial = (15 * d, q2, q3, 3, 3, front["initial"])

    def step(state, a):
        q1, q2, q3, x, y, clock = state
        if (y in (0, 1) and a == 1) or (x, y, a) == (2, 2, 0):
            return None
        q1, b = generator_action(a, q1, 4)
        q2, c = generator_action(b, q2, 4)
        q3, _ = generator_action(c, q3, 4)
        return (q1, q2, q3, y, a, front["edges"][clock][a]), b

    prefix, origins, current = [], set(initial_origin), initial
    for a in PREFIXES[f]:
        following = step(current, a)
        if following is None:
            return {"word": None} if first_word_only else {
                "states": [], "edges": [], "starts": [], "terminals": [], "prefix": []}
        target, b = following
        prefix.append((current, a, b))
        origins = {t for source in origins for t in origin_edges[source, a]}
        current = target
    states = [current + (origin,) for origin in sorted(origins)]
    indices = {state: i for i, state in enumerate(states)}
    starts = list(range(len(states)))
    parents = [None for _ in states] if first_word_only else None
    edges, reverse, terminals = [], [[] for _ in states], []
    cursor = 0
    while cursor < len(states):
        source = states[cursor]
        if (source[:3] == (0, 0, 0) and source[4] in (1, 2)
                and source[3:5] != (2, 2) and front["accepting"][source[5]]
                and source[6] == final_origin):
            if first_word_only:
                letters, node = [], cursor
                while parents[node] is not None:
                    node, letter = parents[node]
                    letters.append(letter)
                return {"word": PREFIXES[f] + tuple(reversed(letters)), "visited_states": cursor + 1}
            terminals.append(cursor)
        outgoing = []
        for a in range(3):
            following = step(source[:6], a)
            if following is None:
                continue
            target, b = following
            for origin in origin_edges[source[6], a]:
                state = target + (origin,)
                if state not in indices:
                    indices[state] = len(states)
                    states.append(state)
                    reverse.append([])
                    if parents is not None:
                        parents.append((cursor, a))
                index = indices[state]
                outgoing.append((index, a, b))
                reverse[index].append(cursor)
        edges.append(outgoing)
        cursor += 1
    if first_word_only:
        return {"word": None, "visited_states": len(states)}
    live, todo = set(terminals), list(terminals)
    while todo:
        for source in reverse[todo.pop()]:
            if source not in live:
                live.add(source)
                todo.append(source)
    ordered = sorted(live)
    ids = {old: new for new, old in enumerate(ordered)}
    return {
        "states": [states[i] for i in ordered],
        "edges": [[(ids[t], a, b) for t, a, b in edges[i] if t in live] for i in ordered],
        "starts": [ids[i] for i in starts if i in live],
        "terminals": [ids[i] for i in terminals],
        "prefix": prefix,
        "reachable_states": len(states),
    }


def weighted(graph, values, s, p):
    def weight(control, q, a):
        return values.get(("weight", control, q, a), Fraction(0))

    d, e = s & 1, p & 1
    initial = values["offset", p] - values["offset", s]
    q = 15 * e
    for a in PREFIXES[d]:
        initial += weight(p, q, a)
        q, _ = generator_action(a, q, 4)
    for state, a, b in graph["prefix"]:
        initial += weight(p, state[1], b) - weight(s, state[0], a)
    edges = [[(target, weight(p, state[1], b) - weight(s, state[0], a), a)
              for target, a, b in outgoing]
             for state, outgoing in zip(graph["states"], graph["edges"])]
    terminal = -2 * weight(p, 0, 0)
    return initial, edges, terminal, -int(d == 0 and e == 1)


def verify_potential(edges, starts, terminals, initial, final, bound, potential):
    if len(potential) != len(edges):
        raise ValueError("potential does not cover every state")
    if any(initial > potential[s] for s in starts):
        raise ValueError("initial inequality fails")
    if any(potential[s] + cost > potential[t]
           for s, outgoing in enumerate(edges) for t, cost, _ in outgoing):
        raise ValueError("extension inequality fails")
    if any(potential[t] + final > bound for t in terminals):
        raise ValueError("terminal inequality fails")


def eliminate_zero_interiors(edges, starts, terminals):
    portals = set(starts) | set(terminals)
    for source, outgoing in enumerate(edges):
        for target, cost, _ in outgoing:
            if cost:
                portals.update((source, target))
    ordered = sorted(portals)
    ids = {state: i for i, state in enumerate(ordered)}
    compressed = [[] for _ in ordered]
    lifts = [[] for _ in ordered]
    for source in ordered:
        outgoing = compressed[ids[source]]
        for target, cost, letter in edges[source]:
            if cost:
                outgoing.append((ids[target], cost, (letter,)))
                lifts[ids[source]].append(((source, target, cost, letter),))
        todo, paths = [source], {source: ()}
        while todo:
            state = todo.pop()
            for target, cost, letter in edges[state]:
                if cost or target in paths:
                    continue
                paths[target] = paths[state] + ((state, target, cost, letter),)
                if target in portals:
                    outgoing.append((ids[target], Fraction(0), tuple(edge[-1] for edge in paths[target])))
                    lifts[ids[source]].append(paths[target])
                else:
                    todo.append(target)
    return {"edges": compressed, "starts": [ids[s] for s in starts],
            "terminals": [ids[t] for t in terminals], "portals": ordered, "lifts": lifts}


def decide(edges, starts, terminals, initial, final, bound):
    if not starts:
        return {"status": "empty", "potential": []}
    count = len(edges)
    distance = [None] * count
    paths = [None] * count
    for start in starts:
        distance[start] = initial
        paths[start] = ()
    for iteration in range(count + 1):
        for terminal in terminals:
            if distance[terminal] is not None and distance[terminal] + final > bound:
                return {"status": "violating_path", "path": paths[terminal],
                        "difference": distance[terminal] + final}
        updated, next_paths = distance.copy(), paths.copy()
        changed = False
        for source, outgoing in enumerate(edges):
            if distance[source] is None:
                continue
            for target, cost, letter in outgoing:
                candidate = distance[source] + cost
                if updated[target] is None or candidate > updated[target]:
                    updated[target] = candidate
                    next_paths[target] = (paths[source], source, target, cost, letter)
                    changed = True
        if not changed:
            if any(value is None for value in distance):
                raise ValueError("graph contains unreachable states")
            verify_potential(edges, starts, terminals, initial, final, bound, distance)
            return {"status": "verified", "potential": distance}
        if iteration == count - 1:
            target = next(i for i in range(count) if updated[i] != distance[i])
            path = unfold(next_paths[target])
            positions, total = {}, Fraction(0)
            for i, edge in enumerate(path):
                source = edge[0]
                if source not in positions or total < positions[source][1]:
                    positions[source] = (i, total)
                total += edge[2]
                target = edge[1]
                if target in positions and total > positions[target][1]:
                    cycle = path[positions[target][0]:i + 1]
                    return {"status": "positive_cycle", "path": path, "cycle": cycle}
            raise AssertionError("strict nth relaxation has no positive closed subwalk")
        distance, paths = updated, next_paths
    raise AssertionError("unreachable relaxation state")


def unfold(path):
    result = []
    while path:
        path, source, target, cost, letter = path
        result.append((source, target, cost, letter))
    return list(reversed(result))


def load_candidate():
    source = json.loads((HERE / "sparse_quotient.json").read_text())
    if source["status"] != "producer_quotient_exact_feasible":
        raise ValueError("expected the saved rational candidate")
    stable, pred, controls = image_domain(cones())
    support = {tuple(key) for key in source["support"]}
    keys = []
    for s in sorted(stable):
        keys.append(("offset", s))
        keys.extend(sorted(key for key in support if key[1] == s))
    raw = source["quotient_solver"]["values"]
    if len(raw) != len(keys) + source["quotient_components"]:
        raise ValueError("candidate variable order or length changed")
    values = dict(zip(keys, map(Fraction, raw[:len(keys)])))
    if any(value < 0 for key, value in values.items() if key[0] == "weight"):
        raise ValueError("negative rank coefficient")
    return values, pred, controls


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=HERE / "verification_compression.json")
    args = parser.parse_args()
    values, pred, controls = load_candidate()
    cases, cache = [], {}
    for (s, p), r in sorted(controls.items()):
        if any(key[0] == "weight" and key[1] in (s, p) and value for key, value in values.items()):
            continue
        difference = values["offset", p] - values["offset", s]
        bound = -int(s & 1 == 0 and p & 1 == 1)
        if difference <= bound:
            continue
        for f in sorted(pred[s]):
            case = (f, s & 1, p & 1, block(p & 31) & 1)
            witness = geometry(*case, first_word_only=True)
            if witness["word"] is not None:
                word = witness["word"]
                following = dual(word)
                if following is None:
                    raise AssertionError("accepted witness has no dual")
                if check_word(word, f, s, p, values) != difference:
                    raise AssertionError("direct rank replay disagrees")
                cases.append({"case": [f, s, p, r], "geometry": case,
                              "status": "violating_path", "word": word,
                              "following": following[1], "difference": str(difference),
                              "bound": bound, "visited_states": witness["visited_states"]})
                break
        if cases:
            break
    for (s, p), r in sorted(controls.items()):
        if cases and cases[-1]["status"] in ("violating_path", "positive_cycle"):
            break
        for f in sorted(pred[s]):
            case = (f, s & 1, p & 1, block(p & 31) & 1)
            if case not in cache:
                cache.clear()
                cache[case] = deterministic_geometry(*case)
            graph = cache[case]
            initial, edges, final, bound = weighted(graph, values, s, p)
            result = decide(edges, graph["starts"], graph["terminals"], initial, final, bound)
            summary = {"case": [f, s, p, r], "geometry": case, "states": len(edges),
                       "edges": sum(map(len, edges)), "status": result["status"]}
            if result["status"] == "violating_path":
                path = unfold(result["path"])
                word = PREFIXES[f] + tuple(edge[-1] for edge in path)
                following = dual(word)
                if following is None or following[0] != s & 1:
                    raise AssertionError("path failed direct dual replay")
                if check_word(word, f, s, p, values) != result["difference"]:
                    raise AssertionError("direct rank replay disagrees")
                summary.update(word=word, following=following[1], difference=str(result["difference"]), bound=bound)
            elif result["status"] == "positive_cycle":
                summary.update(cycle=[[a, b, str(c), d] for a, b, c, d in result["cycle"]])
            elif result["status"] == "verified":
                summary["potential"] = list(map(str, result["potential"]))
            cases.append(summary)
            print(json.dumps({k: v for k, v in summary.items() if k != "potential"}), flush=True)
            if result["status"] in ("violating_path", "positive_cycle"):
                break
        else:
            continue
        break
    complete = len(cases) == sum(len(pred[s]) for s, p in controls)
    passed = complete and all(c["status"] in ("verified", "empty") for c in cases)
    sources = ("verification_compression.py", "left_rank.py", "coupled_birth_rank.py",
               "coupled_image_rank.py", "first_image_rank.py", "front_word_rank.py",
               "second_image_rank.py", "second_origin_image.py", "free_origin_image.py",
               "third_guard_rank.py", "moving_front.json")
    data = {"cases": cases, "all_cases_checked": complete, "candidate_all_word_rank_proved": passed,
            "candidate_sha256": hashlib.sha256((HERE / "sparse_quotient.json").read_bytes()).hexdigest(),
            "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources},
            "all_onset_exclusion_proved": False}
    args.output.write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({k: v for k, v in data.items() if k != "cases"}), flush=True)


if __name__ == "__main__":
    main()
