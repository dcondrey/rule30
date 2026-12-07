from __future__ import annotations

import hashlib
import json
from collections import deque
from fractions import Fraction
from pathlib import Path

from coupled_birth_rank import cones
from coupled_image_rank import image_domain
from finite_bridge import block
from first_image_rank import graph, path
from front_word_rank import recognizer, front_graph
from left_rank import PREFIXES, dual, generator_action
from second_image_rank import reverse_machine
from signed_refinement import save
from third_guard import evaluate
from third_guard_rank import augment, compact
from two_carry_rank import features

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def value(x, s, word):
    return x["offset", s] + sum(n * x["weight", s, q1, q2, a]
        for (q1, q2, a), n in features(word, s & 1, block(s & 31) & 1).items())


def validate(x, graph, f, s, p, r):
    if graph["empty"]:
        return {"f": f, "s": s, "p": p, "r": r, "empty": True}, None
    w = lambda control, q1, q2, a: x["weight", control, q1, q2, a]
    d, e, g = s & 1, p & 1, block(p & 31) & 1
    q2, q3 = 15 * e, 15 * g
    for a in PREFIXES[e]:
        q3, _ = generator_action(a, q3, 4)
    initial = x["offset", p] - x["offset", s]
    for a in PREFIXES[d]:
        initial += w(p, q2, q3, a)
        q2, c = generator_action(a, q2, 4)
        q3, _ = generator_action(c, q3, 4)
    q1 = 15 * d
    for a in PREFIXES[f]:
        old1, old2, old3 = q1, q2, q3
        q1, b = generator_action(a, q1, 4)
        q2, c = generator_action(b, q2, 4)
        q3, _ = generator_action(c, q3, 4)
        initial += w(p, old2, old3, b) - w(s, old1, old2, a)
    start, live = graph["start"], graph["live"]
    assert (q1, q2, q3) == (start[0], start[1], start[-1])
    distance, parent = {start: initial}, {}
    todo, queued = deque([start]), {start}
    counterword, cycle_cert = None, None
    bound = -int(d == 0 and e == 1)
    while todo and counterword is None:
        source = todo.popleft()
        queued.remove(source)
        for target, a, b in graph["edges"][source]:
            if target not in live:
                continue
            cost = w(p, source[1], source[-1], b) - w(s, source[0], source[1], a)
            candidate = distance[source] + cost
            if target in distance and candidate <= distance[target]:
                continue
            distance[target], parent[target] = candidate, (source, a, cost)
            node, seen = target, set()
            while node in parent and node not in seen:
                seen.add(node)
                node = parent[node][0]
            if node in seen:
                base, letters, cycle_edges, gain = node, [], [], Fraction(0)
                while True:
                    end = node
                    node, letter, delta = parent[node]
                    emitted = generator_action(letter, node[0], 4)[1]
                    letters.append(letter)
                    cycle_edges.append((list(node), letter, list(end), emitted))
                    gain += delta
                    if node == base:
                        break
                if gain > 0:
                    prefix, suffix = PREFIXES[f] + path(graph, start, base), path(graph, base)
                    trial = prefix + suffix
                    first = dual(trial)
                    assert first is not None
                    difference = value(x, p, first[1]) - value(x, s, trial)
                    repeats = max(1, int((bound - difference) // gain) + 1)
                    counterword = prefix + tuple(reversed(letters)) * repeats + suffix
                    cycle_cert = {"f": f, "s": s, "p": p, "r": r, "base": list(base),
                                  "edges": list(reversed(cycle_edges)), "prefix": list(prefix), "suffix": list(suffix)}
                    break
            if target not in queued:
                queued.add(target)
                todo.append(target)
    if counterword is None:
        assert distance.keys() == live
        maximum = max(distance[t] - 2 * w(p, 0, 0, 0) for t in graph["terminals"])
        if maximum <= bound:
            cert = {"f": f, "s": s, "p": p, "r": r, "empty": False, "maximum": str(maximum),
                    "potential": [[list(t), str(distance[t])] for t in sorted(live)]}
            compact(cert)
            return cert, None
        node = next(t for t in graph["terminals"] if distance[t] - 2 * w(p, 0, 0, 0) == maximum)
        letters = []
        while node != start:
            node, a, _ = parent[node]
            letters.append(a)
        counterword = PREFIXES[f] + tuple(reversed(letters))
    first = dual(counterword)
    assert first is not None
    difference = value(x, p, first[1]) - value(x, s, counterword)
    assert difference > bound
    return {"f": f, "s": s, "p": p, "r": r, "word": list(counterword), "following": list(first[1]),
            "branches": [d, e], "difference": str(difference), "bound": bound, "live_cycle": cycle_cert}, counterword


def main():
    point = json.loads((HERE / "two_carry_rank.json").read_text())
    assert point["status"] == "exact_finite_candidate"
    stable, pred, controls = image_domain(cones())
    keys = []
    for s in sorted(stable):
        keys.append(("offset", s))
        keys.extend(("weight", s, q1, q2, a) for q1 in range(16) for q2 in range(16) for a in range(3))
    assert len(keys) == len(point["values"]) == 33836
    x = dict(zip(keys, map(Fraction, point["values"])))
    M, D, bases, graphs = reverse_machine(), recognizer(1), {}, {}
    certs, counter, control = [], None, None
    for (s, p), r in sorted(controls.items()):
        for f in sorted(pred[s]):
            case = (f, s & 1, p & 1, block(p & 31) & 1)
            if case not in graphs:
                prefix = case[:3]
                if prefix not in bases:
                    bases[prefix] = front_graph(graph(*prefix, M), D, f)
                graphs[case] = augment(bases[prefix], *case)
                print(json.dumps({"case": case, "live": len(graphs[case]["live"])}), flush=True)
            cert, word = validate(x, graphs[case], f, s, p, r)
            if word is not None:
                counter = cert
                control = evaluate(list(word), s + 128 * r)
                assert control["third_guard_accepted"] and control["next_seven_control"] == p
                break
            certs.append(cert)
        if counter is not None:
            break
    sources = (Path(__file__), HERE / "two_carry_rank.py", HERE / "third_guard_rank.py", HERE / "TWO_CARRY_PREREGISTRATION.md")
    save(HERE / "two_carry_validation.json", {"residue": 1, "counterexample": counter,
         "descent_certificates": certs, "complete_three_guard_control": control,
         "producer_all_word_descent": counter is None, "all_word_rank_proved": False,
         "all_onset_exclusion_proved": False, "representatives_closed": [],
         "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
         "artifact_sha256": {"two_carry_rank.json": hashlib.sha256((HERE / "two_carry_rank.json").read_bytes()).hexdigest()}})
    print(json.dumps({"cases": len(certs), "counter": None if counter is None else
                      {k: counter[k] for k in ("f", "s", "p", "difference", "bound", "word")}}), flush=True)


if __name__ == "__main__":
    main()
