from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from fractions import Fraction
from pathlib import Path

from verify_coverage import DRIVE, cells, finite_step, full_step, integer, reject, shrink
from verify_coupled_image_rank import domain, transition
from verify_first_image_rank import image_product
from verify_front_word_rank import product_graph, recognizer, signed_point, potentials
from verify_left_rank import INV, PREFIXES, dual, left_step, sig, word_inverse
from verify_moving_front import high
from verify_second_origin_image import machine, START, FINAL, member

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def head(p):
    row = cells(p, 5)
    for c in DRIVE:
        row = shrink(row, c)
    assert len(row) == 1
    return row[0]


def three_graph(base, f, d, e, g):
    q2, section = word_inverse(PREFIXES[d], 15 * e)
    q3, _ = word_inverse(PREFIXES[e] + section, 15 * g)
    q1 = 15 * d
    for a in PREFIXES[f]:
        q1, b = INV[a, q1]
        q2, c = INV[b, q2]
        q3, _ = INV[c, q3]
    assert base["start"][:2] == (q1, q2)
    start = (*base["start"], q3)
    reached, todo, edges, backwards = {start}, [start], {}, {}
    while todo:
        s = todo.pop()
        targets = []
        for t, a, b in base["edges"][s[:-1]]:
            if t not in base["live"]:
                continue
            _, emitted = INV[b, s[1]]
            carry, _ = INV[emitted, s[-1]]
            target = (*t, carry)
            targets.append((target, a, b))
            backwards.setdefault(target, set()).add(s)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[s] = targets
    terminals = {s for s in reached if s[:-1] in base["terminals"] and s[-1] == 0}
    live, todo = set(terminals), list(terminals)
    while todo:
        for source in backwards.get(todo.pop(), ()):
            if source not in live:
                live.add(source)
                todo.append(source)
    return {"start": start, "edges": edges, "live": live, "terminals": terminals,
            "prefix_edges": base["prefix_edges"], "empty": start not in live}


def full_control(c, control):
    word, current, macros = tuple(c["word"]), tuple(c["word"]), []
    for _ in range(3):
        answer = dual(current)
        assert answer is not None
        d, current = answer
        macros.append({"branch": d, "following": list(current)})
    assert control["macros"] == macros and c["following"] == macros[0]["following"]
    left = [sig(tuple(reversed(word)))]
    row = cells(c["s"] + 128 * c["r"], 11)
    right = [integer(row)]
    for t in range(12):
        left.append(left_step(left[-1], DRIVE[t % 4]))
        row = finite_step(row, DRIVE[t % 4])
        right.append(integer(row))
    assert c["p"] == control["next_seven_control"] == right[4] & 127
    assert control["forced_third_head"] == head(c["p"]) == right[8] & 1
    assert [m["branch"] for m in macros] == [right[t] & 1 for t in (0, 4, 8)]
    assert control["third_macro_exists"] is True and control["third_guard_accepted"] is True
    assert control["left_rows_hex"] == [hex(z) for z in left]
    assert control["right_rows_hex"] == [hex(z) for z in right]
    width = left[0].bit_length()
    initial = sum((left[0] >> j & 1) << (width - 1 - j) for j in range(width))
    initial |= right[0] << (width + 1)
    full = [initial]
    for t in range(12):
        full.append(full_step(full[-1], width + t))
    assert control["initial_low_position"] == -width
    assert control["full_rows_hex"] == [hex(z) for z in full]
    trace = [z >> (width + t) & 1 for t, z in enumerate(full)]
    assert trace == [DRIVE[t % 4] for t in range(13)] == control["center_trace"]
    assert control["center_matches_through_12"] is True and control["first_center_mismatch"] is None


def counter(trial, residue, x, cones, pred, graphs):
    c = trial["counterexample"]
    assert c is not None and trial["all_word_descent_proved"] is False
    f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
    assert cones[s, r] == p and f in pred[s]
    u = tuple(c["word"])
    assert u[:4] == PREFIXES[f] and len(u) >= 9
    physical = sig(tuple(reversed(u)))
    assert physical.bit_length() % 4 == residue
    assert high(physical) == (275, 379, 19, 123)[residue]
    assert member(machine(), tuple(reversed(u)))
    g = graphs[f, s & 1, p & 1, head(p)]
    node = g["start"]
    for a in u[4:]:
        targets = [t for t, letter, _ in g["edges"][node] if letter == a and t in g["live"]]
        assert len(targets) == 1
        node = targets[0]
    assert node in g["terminals"]
    row, bound = transition(c, s, p)
    gain = sum(x[key] * a for key, a in row.items())
    assert gain == Fraction(c["difference"]) > bound == c["bound"]
    full_control(c, trial["complete_three_guard_control"])
    return {"word_length": len(u), "physical_width": physical.bit_length(), "gain": str(gain), "bound": bound}


def scope(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["all_word_rank_proved"] is False and data["prefix_edges_are_one_orbit"] is False


def main():
    data = json.loads((HERE / "third_guard_rank.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    for name, digest in data["artifact_sha256"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
    scope(data)
    for a in range(3):
        assert {INV[a, q][0] for q in range(16)} == set(range(16))
    assert INV[0, 0] == (0, 0)
    assert all((INV[0, q][0] == 0) == (q == 0) for q in range(16))
    cones, stable, pred, edges = domain(data)
    front = json.loads((HERE / "front_word_rank.json").read_text())
    assert [c["residue"] for c in data["results"]] == [1, 3]
    results, contexts = [], []
    for result in data["results"]:
        residue = result["residue"]
        D = next(c["recognizer"] for c in front["results"] if c["residue"] == residue)
        recognizer(D)
        bases, graphs = {}, {}
        for case, states, edge_count, terminals in result["graph_counts"]:
            f, d, e, g = case
            key = tuple(case)
            if tuple(case[:3]) not in bases:
                bases[tuple(case[:3])] = product_graph(image_product(f, d, e, language=machine(), endpoints=(START, FINAL)), D, f)
            graph = three_graph(bases[tuple(case[:3])], f, d, e, g)
            assert states == len(graph["live"]) and terminals == len(graph["terminals"])
            assert edge_count == sum(t in graph["live"] for s in graph["live"] for t, a, b in graph["edges"][s])
            graphs[key] = graph
        assert [c["artifact"] for c in result["trials"]] == ["signed_second_image.json", "potential_face_candidate_4.json"]
        for trial in result["trials"]:
            x = signed_point(trial["artifact"])
            for c in trial["descent_certificates"]:
                f, s, p = [c[k] for k in ("f", "s", "p")]
                g = graphs[f, s & 1, p & 1, head(p)]
                expanded = dict(c)
                if not c["empty"]:
                    exceptions = {tuple(t): v for t, v in c["potential_exceptions"]}
                    assert len(exceptions) == len(c["potential_exceptions"]) and exceptions.keys() <= g["live"]
                    expanded["potential"] = [[list(t), exceptions.get(t, c["potential_default"])] for t in sorted(g["live"])]
                potentials([expanded], x, cones, pred, {(f, s & 1, p & 1): g}, False)
            info = counter(trial, residue, x, cones, pred, graphs)
            results.append({"residue": residue, "artifact": trial["artifact"], **info})
            contexts.append((trial, residue, x, cones, pred, graphs))
        print(json.dumps({"residue": residue, "independent_three_carry_graphs_replayed": len(graphs)}), flush=True)
    negatives = []
    trial, residue, x, cones, pred, graphs = contexts[0]

    def bad_case(name, mutate):
        bad = copy.deepcopy({k: trial[k] for k in ("all_word_descent_proved", "counterexample", "complete_three_guard_control")})
        mutate(bad)
        reject(lambda c: counter(c, residue, x, cones, pred, graphs), bad)
        negatives.append(name)

    bad_case("exact rank gain altered", lambda c: c["counterexample"].__setitem__("difference", "0"))
    bad_case("forced lawful third head altered", lambda c: c["complete_three_guard_control"].__setitem__("forced_third_head", 0))
    bad_case("complete third right macro discarded", lambda c: c["complete_three_guard_control"]["right_rows_hex"].pop())
    bad_case("complete full third macro changed", lambda c: c["complete_three_guard_control"]["full_rows_hex"].__setitem__(12, "0x0"))
    bad_case("absolute clock component changed", lambda c: c["counterexample"]["word"].append(0))
    bad_case("failed saved table promoted to all-word descent", lambda c: c.__setitem__("all_word_descent_proved", True))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    reject(scope, bad)
    negatives.append("finite three-guard test promoted to all-onset exclusion")
    sources = (Path(__file__), HERE / "verify_front_word_rank.py", HERE / "verify_first_image_rank.py",
               HERE / "verify_coupled_image_rank.py", HERE / "verify_left_rank.py", HERE / "verify_coverage.py",
               HERE / "verify_second_origin_image.py", HERE / "THREE_GUARD_PREREGISTRATION.md")
    receipt = {"verified": True, "results": results, "third_carry_normalization_zero_acceptance_proved": True,
               "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in
                                   ("third_guard_rank.json", "signed_second_image.json", "potential_face_candidate_4.json", "front_word_rank.json")}}
    (HERE / "third_guard_rank_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"verified": True, "results": results, "negative_controls_rejected": len(negatives)}), flush=True)


if __name__ == "__main__":
    main()
