from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject
from verify_left_rank import sig, PREFIXES, INV
from verify_moving_front import step, high
from verify_second_origin_image import machine, START, FINAL
from verify_coupled_image_rank import domain, transition, scope
from verify_coupled_universal_rank import check_control
from verify_first_image_rank import image_product

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def recognizer(D):
    residue, color = D["residue"], D["color"]
    assert residue in range(4) and color == (1 if residue & 1 else 2)
    expected = (275, 379, 19, 123)[residue]
    patterns = {q: set() for q in range(4)}
    for tail in product(range(3), repeat=4):
        core = (color,) + tail
        start = high(sig(core))
        for q in range(4):
            n = 12 + q
            row = start
            for _ in range(n - 5):
                row = step(row)
            if (2 * n - int(color == 1)) % 4 == residue and row == expected:
                patterns[q].add(tuple(reversed(core)))
    assert D["patterns"] == [[q, [list(w) for w in sorted(patterns[q])]] for q in range(4)]
    prefixes = {()}
    for words in patterns.values():
        for word in words:
            prefixes.update(word[:i] for i in range(1, 6))
    raw = [(tuple(s), count) for s, count in D["raw_states"]]
    assert raw[0] == ((), 0) and len(raw) == len(set(raw))
    ids = {s: i for i, s in enumerate(raw)}
    edges, accepting = [], []
    for suffix, count in raw:
        assert suffix in prefixes and count in range(13)
        accepting.append(count >= 9 and suffix in patterns[count - 9])
        row = []
        for a in range(3):
            word = suffix + (a,)
            next_suffix = max((p for p in prefixes if not p or len(p) <= len(word) and word[-len(p):] == p), key=len)
            next_count = count + 1 if count < 8 else 10 if count == 8 else 9 + (count - 8) % 4
            assert (next_suffix, next_count) in ids
            row.append(ids[next_suffix, next_count])
        edges.append(row)
    assert edges == D["raw_edges"] and accepting == D["raw_accepting"]
    reached, todo = {0}, deque([0])
    while todo:
        for t in edges[todo.popleft()]:
            if t not in reached:
                reached.add(t)
                todo.append(t)
    assert reached == set(range(len(raw)))
    parts = D["partition"]
    assert len(parts) == len(raw) and set(parts) == set(range(len(D["edges"])))
    assert D["initial"] == parts[0] and len(D["accepting"]) == len(D["edges"])
    for i, part in enumerate(parts):
        assert D["accepting"][part] == accepting[i]
        assert D["edges"][part] == [parts[t] for t in edges[i]]


def product_graph(base, D, f):
    q = D["initial"]
    for a in PREFIXES[f]:
        q = D["edges"][q][a]
    start = base["start"] + (q,)
    todo, reached, edges, reverse = deque([start]), {start}, {}, {}
    while todo:
        source = todo.popleft()
        targets = []
        for t, a, b in base["edges"][source[:-1]]:
            if t not in base["live"]:
                continue
            target = t + (D["edges"][source[-1]][a],)
            targets.append((target, a, b))
            reverse.setdefault(target, []).append(source)
            if target not in reached:
                reached.add(target)
                todo.append(target)
        edges[source] = targets
    terminals = {s for s in reached if s[:-1] in base["terminals"] and D["accepting"][s[-1]]}
    live, todo = set(terminals), deque(terminals)
    while todo:
        for s in reverse.get(todo.popleft(), ()):
            if s not in live:
                live.add(s)
                todo.append(s)
    return {"start": start, "edges": edges, "live": live, "terminals": terminals,
            "empty": start not in live, "prefix_edges": base["prefix_edges"]}


def signed_point(name):
    data = json.loads((HERE / name).read_text())
    pairs = [(tuple(k), Fraction(v)) for k, v in data["primal_values"] if k[0] in ("weight", "offset")]
    x = dict(pairs)
    assert len(pairs) == len(x) == 2156
    return x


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
    g = graphs[f, s & 1, p & 1]
    node = g["start"]
    for a in u[4:]:
        choices = [t for t, b, _ in g["edges"][node] if b == a and t in g["live"]]
        assert len(choices) == 1
        node = choices[0]
    assert node in g["terminals"]
    row, bound = transition(c, s, p)
    gain = sum(x[key] * a for key, a in row.items())
    assert gain == Fraction(c["difference"]) > bound == c["bound"]
    check_control(trial["complete_coupled_control"])
    return {"word_length": len(u), "gain": str(gain), "bound": bound, "physical_width": physical.bit_length()}


def potentials(certs, x, cones, pred, graphs, complete):
    expected = {(f, s, p) for (s, r), p in cones.items() if s in pred for f in pred[s]}
    given = {(c["f"], c["s"], c["p"]) for c in certs}
    assert len(given) == len(certs) and given <= expected
    if complete:
        assert given == expected
    w = lambda s, q, a: x["weight", s, q, a]
    for c in certs:
        f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
        assert cones[s, r] == p and f in pred[s]
        g = graphs[f, s & 1, p & 1]
        assert g["empty"] == c["empty"]
        if g["empty"]:
            continue
        h = {tuple(state): Fraction(v) for state, v in c["potential"]}
        assert len(h) == len(c["potential"]) and h.keys() == g["live"]
        initial = x["offset", p] - x["offset", s]
        q = 15 * (p & 1)
        for a in PREFIXES[s & 1]:
            initial += w(p, q, a)
            q, _ = INV[a, q]
        for source, a, target, b in g["prefix_edges"]:
            initial += w(p, source[1], b) - w(s, source[0], a)
        assert h[g["start"]] >= initial
        for source in g["live"]:
            for target, a, b in g["edges"][source]:
                if target in g["live"]:
                    assert h[target] >= h[source] + w(p, source[1], b) - w(s, source[0], a)
        maximum = max(h[t] - 2 * w(p, 0, 0) for t in g["terminals"])
        assert maximum == Fraction(c["maximum"]) <= -int(s & 1 == 0 and p & 1 == 1)


def replay(data, check_fingerprints=True):
    if check_fingerprints:
        for name, digest in data["source_sha256"].items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    assert data["color2_tested"] is False
    cones, stable, pred, edges = domain(data)
    base = {case: image_product(*case, language=machine(), endpoints=(START, FINAL)) for case in product(range(2), repeat=3)}
    results, saved_graphs = [], {}
    assert [c["residue"] for c in data["results"]] == [1, 3]
    for result in data["results"]:
        D, residue = result["recognizer"], result["residue"]
        assert D["residue"] == residue
        recognizer(D)
        graphs = {case: product_graph(g, D, case[0]) for case, g in base.items()}
        saved_graphs[residue] = graphs
        counts = [[list(case), len(g["live"]), sum(t in g["live"] for s in g["live"] for t, a, b in g["edges"][s]), len(g["terminals"])]
                  for case, g in graphs.items()]
        assert result["graph_counts"] == counts
        for trial in result["trials"]:
            x = signed_point(trial["artifact"])
            potentials(trial["descent_certificates"], x, cones, pred, graphs, trial["all_word_descent_proved"])
            if trial["all_word_descent_proved"]:
                assert trial["counterexample"] is None and trial["complete_coupled_control"] is None
                outcome = {"all_word_descent_proved": True, "cases": len(trial["descent_certificates"])}
            else:
                outcome = counter(trial, residue, x, cones, pred, graphs)
            results.append({"residue": residue, "artifact": trial["artifact"], "validation": outcome})
    return results, saved_graphs, cones, pred


def main():
    data = json.loads((HERE / "front_word_rank.json").read_text())
    results, saved_graphs, cones, pred = replay(data)
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    D = data["results"][0]["recognizer"]
    bad = copy.deepcopy(D)
    bad["raw_edges"][0][0] ^= 1
    bad_case("front suffix recognizer transition changed", bad, recognizer)
    bad = copy.deepcopy(D)
    bad["accepting"][bad["initial"]] = True
    bad_case("short word promoted to actual front domain", bad, recognizer)
    bad = copy.deepcopy(D)
    bad["patterns"][1][1].pop()
    bad_case("possible actual-front seed omitted", bad, recognizer)
    bad = copy.deepcopy(D)
    bad["partition"][0] = (bad["partition"][0] + 1) % len(bad["edges"])
    bad_case("recognizer quotient loses initial equivalence", bad, recognizer)
    first_result = next(result for result in data["results"] if any(t["counterexample"] is not None for t in result["trials"]))
    trial = next(t for t in first_result["trials"] if t["counterexample"] is not None)
    residue = first_result["residue"]
    x = signed_point(trial["artifact"])
    validate = lambda t: counter(t, residue, x, cones, pred, saved_graphs[residue])
    bad = copy.deepcopy(trial)
    bad["counterexample"]["difference"] = "0"
    bad_case("front-domain signed gain erased", bad, validate)
    bad = copy.deepcopy(trial)
    bad["counterexample"]["word"][-1] = 2
    bad_case("front-domain physical clock component changed", bad, validate)
    bad = copy.deepcopy(trial["complete_coupled_control"])
    bad["right_rows_hex"][1] = "0x0"
    bad_case("front-domain complete legal right tail discarded", bad, check_control)
    bad = copy.deepcopy(trial["complete_coupled_control"])
    bad["singleton_origin"] = True
    bad_case("front-admitted finite pair relabelled actual singleton", bad, check_control)
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("necessary front-domain analysis promoted to exclusion", bad, scope)
    sources = (Path(__file__), HERE / "verify_moving_front.py", HERE / "verify_first_image_rank.py", HERE / "verify_second_origin_image.py",
               HERE / "verify_coupled_image_rank.py", HERE / "verify_coupled_universal_rank.py", HERE / "verify_left_rank.py",
               HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "complete_actual_front_word_recognizers_proved": True, "results": results,
               "all_onset_exclusion_proved": False, "representatives_closed": [], "color2_tested": False,
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"front_word_rank.json": hashlib.sha256((HERE / "front_word_rank.json").read_bytes()).hexdigest(),
                                   **{name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in ("signed_second_image.json", "potential_face_candidate_4.json")}}}
    (HERE / "front_word_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "results", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
