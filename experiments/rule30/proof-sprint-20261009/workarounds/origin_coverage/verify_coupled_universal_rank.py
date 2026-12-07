from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import TABLE, cells, finite_step, integer, reject
from verify_origin_defects import verify_right
from verify_left_rank import INV, BAD, PREFIXES, dual, sig, left_step

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
CONTROLS = tuple(s for s in range(128) if s & 3)


def graph(d, e):
    q2 = 15*e
    for a in PREFIXES[d]:
        q2, _ = INV[a, q2]
    start = (15*d, q2, 3, 3)
    todo, reached, edges, reverse = deque([start]), {start}, {}, {}
    while todo:
        s = todo.popleft()
        outgoing = []
        for a in range(3):
            if s[2:4]+(a,) in BAD or s[3] in (0, 1) and a == 1:
                continue
            q1, b = INV[a, s[0]]
            q2, _ = INV[b, s[1]]
            target = (q1, q2, s[3], a)
            outgoing.append((target, a, b))
            reverse.setdefault(target, []).append(s)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[s] = outgoing
    terminals = {s for s in reached if s[:2] == (0, 0) and s[3] in (1, 2) and s[2:4]+(0,) not in BAD}
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    assert start in live
    return {"start": start, "live": live, "edges": edges, "terminals": terminals}


def cone_map(data):
    rows = data["right_cones"]
    assert len(rows) == 96*16
    actual = {}
    for s in CONTROLS:
        for r in range(16):
            bits = cells(s+(r << 7), 11)
            for c in (0, 0, 1, 1):
                bits = finite_step(bits, c)
            p = integer(bits) & 127
            assert p & 3
            assert rows[len(actual)] == {"s": s, "r": r, "p": p}
            actual[s, r] = p
    return actual


def inequality(label, graphs, cones):
    kind, *args = label
    row = Counter()
    def add(key, c):
        row[key] += c
    if kind == "nonnegative":
        s, q, a = args
        assert s in CONTROLS and q in range(16) and a in range(3)
        add(("weight", s, q, a), -1)
        return row, 0
    s, p, r, *rest = args
    assert cones[s, r] == p
    g = graphs[s & 1, p & 1]
    h = lambda state: ("potential", s, p, tuple(state))
    if kind == "initial":
        assert not rest
        add(("offset", p), 1)
        add(("offset", s), -1)
        add(h(g["start"]), -1)
        q = 15*(p & 1)
        for a in PREFIXES[s & 1]:
            add(("weight", p, q, a), 1)
            q, _ = INV[a, q]
        return row, 0
    if kind == "terminal":
        state, = rest
        state = tuple(state)
        assert state in g["terminals"]
        add(h(state), 1)
        add(("weight", p, 0, 0), -2)
        return row, -int(s & 1 == 0 and p & 1 == 1)
    assert kind == "edge"
    source, a, target, b = rest
    source, target = tuple(source), tuple(target)
    assert source in g["live"] and target in g["live"] and (target, a, b) in g["edges"][source]
    add(h(source), 1)
    add(h(target), -1)
    add(("weight", p, source[1], b), 1)
    add(("weight", s, source[0], a), -1)
    return row, 0


def check_farkas(data, graphs, cones):
    assert data["status"] == "exact_infeasible"
    total, bound = {}, Fraction(0)
    labels = []
    for item in data["witness"]:
        weight = Fraction(item["weight"])
        assert weight > 0
        row, rhs = inequality(item["label"], graphs, cones)
        for key, c in row.items():
            total[key] = total.get(key, Fraction(0))+weight*c
        bound += weight*rhs
        labels.append(item["label"][0])
    assert all(v == 0 for v in total.values()) and bound == Fraction(data["bound"]) < 0
    return {"rows": len(data["witness"]), "bound": str(bound), "row_types": dict(Counter(labels))}


def check_feasible(data, graphs, cones):
    assert data["status"] == "producer_universal_feasible"
    vals = list(map(Fraction, data["rank_values"]))
    assert len(vals) == 4704
    keys = []
    for s in CONTROLS:
        keys.append(("offset", s))
        keys.extend(("weight", s, q, a) for q, a in product(range(16), range(3)))
    x = dict(zip(keys, vals))
    assert all(v >= 0 for key, v in x.items() if key[0] == "weight")
    certs = data["universal_validation"]["certificates"]
    actual = {(s, p) for (s, r), p in cones.items()}
    assert len(certs) == len(actual)
    assert {(c["s"], c["p"]) for c in certs} == actual
    for cert in certs:
        s, p, r = cert["s"], cert["p"], cert["r"]
        assert cones[s, r] == p
        g = graphs[s & 1, p & 1]
        hs = {tuple(t): Fraction(h) for t, h in cert["potential"]}
        assert set(hs) == g["live"] and len(hs) == len(cert["potential"])
        init = x["offset", p]-x["offset", s]
        q = 15*(p & 1)
        for a in PREFIXES[s & 1]:
            init += x["weight", p, q, a]
            q, _ = INV[a, q]
        assert hs[g["start"]] >= init
        for source in g["live"]:
            for target, a, b in g["edges"][source]:
                if target in g["live"]:
                    cost = x["weight", p, source[1], b]-x["weight", s, source[0], a]
                    assert hs[target] >= hs[source]+cost
        maximum = max(hs[t]-2*x["weight", p, 0, 0] for t in g["terminals"])
        assert maximum == Fraction(cert["maximum"]) <= -int(s & 1 == 0 and p & 1 == 1)
    return {"all_word_potential_proved": True, "cases": len(certs),
            "rank_lower_bound": str(min(x["offset", s] for s in CONTROLS))}


def check_control(case):
    assert case["singleton_origin"] is False and case["infinite_center_compatibility"] is False
    assert case["center_matches_through"] == 8
    word, following = tuple(case["word"]), tuple(case["following"])
    first, second = dual(word), dual(following)
    assert first is not None and second is not None and first[1] == following
    assert case["branches"] == [first[0], second[0]]
    left = [int(z, 16) for z in case["left_rows_hex"]]
    assert left[0] == sig(tuple(reversed(word))) and len(left) == 9
    for t in range(8):
        assert left[t+1] == left_step(left[t], (12 >> (t % 4)) & 1)
    assert left[4] == sig(tuple(reversed(following)))
    right = [int(z, 16) for z in case["right_rows_hex"]]
    verify_right(right, case["s"]+(case["r"] << 7))
    assert len(right) == 9 and [right[t] & 1 for t in (0, 4)] == case["branches"]
    width = -case["initial_low_position"]
    initial = sum((left[0] >> j & 1) << (width-1-j) for j in range(width)) | (right[0] << (width+1))
    full = [int(z, 16) for z in case["full_rows_hex"]]
    assert full[0] == initial and initial != 1 and len(full) == 9
    for t, z in enumerate(full[:-1]):
        bits = [0, 0]+cells(z, max(1, z.bit_length()))+[0, 0]
        out = integer([TABLE[4*bits[j]+2*bits[j+1]+bits[j+2]] for j in range(len(bits)-2)])
        assert full[t+1] == out
    assert all((z >> (width+t) & 1) == (12 >> (t % 4) & 1) for t, z in enumerate(full))


def check_scope(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["selected_cones_are_one_orbit"] is False


def main():
    data = json.loads((HERE / "coupled_universal_rank.json").read_text())
    for name, expected in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    check_scope(data)
    cones = cone_map(data)
    graphs = {case: graph(*case) for case in product(range(2), repeat=2)}
    expected = [[list(case), len(g["live"]), sum(t in g["live"] for s in g["live"]
                 for t,a,b in g["edges"][s]), len(g["terminals"])] for case, g in graphs.items()]
    assert data["graph_counts"] == expected
    cases = {(s, p) for (s, r), p in cones.items()}
    assert data["variables"] == 4704+sum(len(graphs[s & 1,p & 1]["live"]) for s,p in cases)
    assert data["inequalities"] == 4608+sum(1+expected[(s & 1)*2+(p & 1)][2]+3 for s,p in cases)
    negative = data["status"] == "exact_infeasible"
    checker = check_farkas if negative else check_feasible
    result = checker(data, graphs, cones)
    for case in data.get("complete_coupled_controls", []):
        check_control(case)
    negatives = []
    def bad_case(name, bad, function):
        reject(function, bad)
        negatives.append(name)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("rank-class result promoted to all-onset exclusion", bad, check_scope)
    bad = copy.deepcopy(data)
    bad["selected_cones_are_one_orbit"] = True
    bad_case("independent lawful cones spliced into one orbit", bad, check_scope)
    bad = copy.deepcopy(data)
    bad["right_cones"][0]["p"] ^= 1
    bad_case("changed lawful right cone", bad, cone_map)
    if negative:
        bad = copy.deepcopy(data)
        bad["witness"][0]["weight"] = str(2*Fraction(bad["witness"][0]["weight"]))
        bad_case("changed rational Farkas multiplier", bad, lambda d: check_farkas(d, graphs, cones))
        bad = copy.deepcopy(data)
        bad["bound"] = "0"
        bad_case("negative Farkas bound erased", bad, lambda d: check_farkas(d, graphs, cones))
        case = copy.deepcopy(data["complete_coupled_controls"][0])
        case["right_rows_hex"][1] = "0x0"
        bad_case("complete legal tail replaced by its prefix", case, check_control)
        case = copy.deepcopy(data["complete_coupled_controls"][0])
        case["full_rows_hex"][2] = "0x0"
        bad_case("finite original-rule full row altered", case, check_control)
        case = copy.deepcopy(data["complete_coupled_controls"][0])
        case["infinite_center_compatibility"] = True
        bad_case("finite coupled control promoted to infinite compatibility", case, check_control)
    else:
        bad = copy.deepcopy(data)
        bad["rank_values"][1] = "-1"
        bad_case("negative weight destroys the declared lower bound", bad, lambda d: check_feasible(d, graphs, cones))
        bad = copy.deepcopy(data)
        bad["universal_validation"]["certificates"][0]["potential"].pop()
        bad_case("missing live potential state", bad, lambda d: check_feasible(d, graphs, cones))
    sources = [HERE / name for name in ("verify_coupled_universal_rank.py", "verify_left_rank.py", "verify_coverage.py",
               "verify_origin_defects.py", "RESULTS.md", "PREREGISTRATION.md")]
    receipt = {"verified": True, "rank_model_status": data["status"], "validation": result,
               "lawful_right_cones": len(cones), "lawful_prefix_edges": len(cases), "graph_counts": expected,
               "complete_coupled_controls": len(data.get("complete_coupled_controls", [])),
               "nonnegative_running_carry_birth_rank_refuted": negative,
               "universal_birth_rank_proved": not negative, "all_onset_exclusion_proved": False,
               "representatives_closed": [], "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"coupled_universal_rank.json": hashlib.sha256((HERE / "coupled_universal_rank.json").read_bytes()).hexdigest()}}
    (HERE / "coupled_rank_verification.json").write_text(json.dumps(receipt, indent=2)+"\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "rank_model_status", "validation", "lawful_right_cones",
                      "lawful_prefix_edges", "complete_coupled_controls", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
