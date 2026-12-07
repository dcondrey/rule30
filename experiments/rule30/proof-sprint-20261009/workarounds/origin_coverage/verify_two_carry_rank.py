from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter, deque
from fractions import Fraction
from itertools import product
from pathlib import Path

from verify_coverage import reject, full_step
from verify_coupled_image_rank import domain
from verify_front_word_rank import recognizer
from verify_left_rank import INV, PREFIXES, dual, sig, word_inverse
from verify_moving_front import high
from verify_second_origin_image import machine, START, FINAL, member
from verify_third_guard_rank import head, full_control

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def features(word, d, e):
    q1, counts = 15 * d, Counter()
    q2, _ = word_inverse(PREFIXES[d], 15 * e)
    for a in word:
        counts[q1, q2, a] += 1
        q1, b = INV[a, q1]
        q2, _ = INV[b, q2]
    assert q1 == q2 == 0
    return counts


def automaton():
    language = machine()
    states = sorted(language)
    indices = {s: i for i, s in enumerate(states)}
    backwards = [[] for _ in states]
    for s in states:
        for a, _, _, t in language[s]:
            backwards[indices[t]].append((a, indices[s]))

    def epsilon(subset):
        answer, todo = set(subset), list(subset)
        while todo:
            for a, t in backwards[todo.pop()]:
                if a == -1 and t not in answer:
                    answer.add(t)
                    todo.append(t)
        return answer

    def advance(mask, a):
        subset = {i for i in range(len(states)) if mask >> i & 1}
        following = {t for i in subset for b, t in backwards[i] if b == a}
        return sum(1 << i for i in epsilon(following))

    initial = sum(1 << i for i in epsilon({indices[FINAL]}))
    return initial, indices[START], advance


def cycle_checker(D):
    initial_mask, terminal_bit, advance = automaton()

    def step(state, a):
        q1, q2, i1, i2, mask, clock, q3 = state
        assert not (i2 in (0, 1) and a == 1 or (i1, i2, a) == (2, 2, 0))
        r1, b = INV[a, q1]
        r2, c = INV[b, q2]
        r3, _ = INV[c, q3]
        mask = advance(mask, a)
        assert mask
        return (r1, r2, i2, a, mask, D["edges"][clock][a], r3), b

    def check(c):
        f, s, p = [c[k] for k in ("f", "s", "p")]
        d, e, g = s & 1, p & 1, head(p)
        q2, section = word_inverse(PREFIXES[d], 15 * e)
        q3, _ = word_inverse(PREFIXES[e] + section, 15 * g)
        node = (15 * d, q2, 3, 3, initial_mask, D["initial"], q3)
        assert tuple(c["prefix"][:4]) == PREFIXES[f]
        for a in c["prefix"]:
            node, _ = step(node, a)
        base = tuple(c["base"])
        assert node == base and c["edges"]
        row = Counter()
        for source, a, target, b in c["edges"]:
            source, target = tuple(source), tuple(target)
            assert source == node and step(source, a) == (target, b)
            row["weight", p, source[1], source[-1], b] += 1
            row["weight", s, source[0], source[1], a] -= 1
            node = target
        assert node == base
        for a in c["suffix"]:
            node, _ = step(node, a)
        assert node[0] == node[1] == node[-1] == 0
        assert node[3] in (1, 2) and node[2:4] != (2, 2)
        assert node[4] >> terminal_bit & 1 and D["accepting"][node[5]]
        return row

    return check


def checks(data, control_data=None):
    assert data["status"] == "exact_finite_candidate" and data["residue"] == 1
    frozen = json.loads((HERE / "third_guard_complete_input_1.json").read_text())
    assert data["basis"] == frozen["basis"] and data["live_cycles"] == frozen["live_cycles"]
    cones, stable, pred, edges = domain(data)
    assert all(head(s) == p & 1 for s, p in edges)
    front = json.loads((HERE / "front_word_rank.json").read_text())
    D = next(c["recognizer"] for c in front["results"] if c["residue"] == 1)
    recognizer(D)
    keys = []
    for s in sorted(stable):
        keys.append(("offset", s))
        keys.extend(("weight", s, q1, q2, a) for q1, q2, a in product(range(16), range(16), range(3)))
    assert len(keys) == len(data["values"]) == 33836
    x = dict(zip(keys, map(Fraction, data["values"])))
    rows, bounds, indices = [], [], {key: i for i, key in enumerate(keys)}

    def row(terms, bound):
        clean = {indices[k]: int(v) for k, v in terms.items() if v}
        assert sum(x[key] * coefficient for key, coefficient in terms.items()) <= bound
        rows.append(sorted(clean.items()))
        bounds.append(bound)

    verify_cycle = cycle_checker(D)
    for c in data["live_cycles"]:
        assert cones[c["s"], c["r"]] == c["p"] and c["f"] in pred[c["s"]]
        row(verify_cycle(c), 0)
    for key in keys:
        if key[0] == "weight":
            row({key: -1}, 0)
    for c in data["basis"]:
        u, v = tuple(c["word"]), tuple(c["following"])
        first, second = dual(u), dual(v)
        assert first is not None and second is not None
        third = dual(second[1])
        assert third is not None
        d, e, g = first[0], second[0], third[0]
        assert first[1] == v and c["branches"] == [d, e] and c["third_branch"] == g
        f = PREFIXES.index(u[:4])
        physical = sig(tuple(reversed(u)))
        assert len(u) >= 9 and physical.bit_length() % 4 == 1 and high(physical) == 379
        assert member(machine(), tuple(reversed(u)))
        before, after = features(u, d, e), features(v, e, g)
        for s, p in sorted(edges):
            if f not in pred[s] or (s & 1, p & 1, head(p)) != (d, e, g):
                continue
            terms = Counter({("offset", p): 1})
            terms["offset", s] -= 1
            for (q1, q2, a), n in after.items():
                terms["weight", p, q1, q2, a] += n
            for (q1, q2, a), n in before.items():
                terms["weight", s, q1, q2, a] -= n
            row(terms, -int(d == 0 and e == 1))
    digest = hashlib.sha256(json.dumps({"variables": keys, "rows": rows, "rhs": bounds}, separators=(",", ":")).encode()).hexdigest()
    assert len(rows) == data["inequalities"] == 37996 and data["variables"] == len(keys)
    assert digest == data["model_sha256"]
    lower = min(x["offset", s] for s in stable)
    assert lower == Fraction(data["uniform_lower_bound"]) == 0
    result = {"variables": len(keys), "exact_inequalities": len(rows), "all_word_lower_bound": str(lower),
              "finite_basis_words": len(data["basis"]), "complete_pump_cycles": len(data["live_cycles"])}
    if control_data is not None:
        c = control_data["counterexample"]
        assert c is not None and control_data["producer_all_word_descent"] is False
        f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
        assert cones[s, r] == p and f in pred[s]
        u, v = tuple(c["word"]), tuple(c["following"])
        physical = sig(tuple(reversed(u)))
        assert u[:4] == PREFIXES[f] and physical.bit_length() % 4 == 1 and high(physical) == 379
        assert len(u) >= 9 and member(machine(), tuple(reversed(u)))
        full_control(c, control_data["complete_three_guard_control"])
        before, after = features(u, s & 1, head(s)), features(v, p & 1, head(p))
        gain = x["offset", p] - x["offset", s]
        gain += sum(n * x["weight", p, *k] for k, n in after.items())
        gain -= sum(n * x["weight", s, *k] for k, n in before.items())
        assert gain == Fraction(c["difference"]) > c["bound"] == -int(s & 1 == 0 and p & 1 == 1)
        result.update(counterword_length=len(u), counter_gain=str(gain), universal_descent=False)
        origin_data = json.loads((HERE / "third_guard_counter_origins.json").read_text())
        history = [int(z, 16) for z in origin_data["complete_singleton_H_hex"]]
        assert history[0] == 1 and all(full_step(z, t) == history[t + 1] for t, z in enumerate(history[:-1]))
        h = physical.bit_length()
        assert h < len(history)
        actual = history[h]
        actual_left = sum((actual >> j & 1) << (h - 1 - j) for j in range(h))
        actual_right = actual >> (h + 1)
        assert actual_left != physical and actual_right != s + 128 * r
        result.update(counter_unique_singleton_clock=h, counter_excluded_from_actual_singleton_left=True,
                      counter_excluded_from_actual_singleton_right=True)
    return result


def scope(data):
    assert data["all_word_rank_proved"] is False and data["all_onset_exclusion_proved"] is False
    assert data["representatives_closed"] == []


def main():
    data = json.loads((HERE / "two_carry_rank.json").read_text())
    validation = json.loads((HERE / "two_carry_validation.json").read_text())
    for item in (data, validation):
        for name, digest in item["source_sha256"].items():
            assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
        for name, digest in item["artifact_sha256"].items():
            assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest
        scope(item)
    result = checks(data, validation)
    negatives = []
    bad = copy.deepcopy(data)
    keys = []
    for s in bad["stable_controls"]:
        keys.append(("offset", s))
        keys.extend(("weight", s, q1, q2, a) for q1, q2, a in product(range(16), range(16), range(3)))
    bad["values"][next(i for i, k in enumerate(keys) if k[0] == "weight")] = "-1"
    reject(checks, bad)
    negatives.append("nonnegative two-carry weight altered")
    bad = copy.deepcopy(data)
    bad["basis"].pop()
    reject(checks, bad)
    negatives.append("retained finite basis word omitted")
    bad = copy.deepcopy(data)
    bad["live_cycles"][0]["edges"][0][0][-1] ^= 1
    front = json.loads((HERE / "front_word_rank.json").read_text())
    D = next(c["recognizer"] for c in front["results"] if c["residue"] == 1)
    reject(cycle_checker(D), bad["live_cycles"][0])
    negatives.append("third inverse carry in a pump cycle altered")
    bad = copy.deepcopy(data)
    bad["model_sha256"] = "0" * 64
    reject(checks, bad)
    negatives.append("finite rational master digest altered")
    bad = copy.deepcopy(data)
    bad["uniform_lower_bound"] = "1"
    reject(checks, bad)
    negatives.append("uniform all-word lower bound altered")
    bad = copy.deepcopy(validation)
    bad["counterexample"]["difference"] = "0"
    reject(lambda v: checks(data, v), bad)
    negatives.append("exact complete-domain counter gain altered")
    bad = copy.deepcopy(validation)
    bad["complete_three_guard_control"]["full_rows_hex"][12] = "0x0"
    reject(lambda v: checks(data, v), bad)
    negatives.append("complete third-macro physical history changed")
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    reject(scope, bad)
    negatives.append("finite rank candidate promoted to all-onset exclusion")
    sources = (Path(__file__), HERE / "verify_left_rank.py", HERE / "verify_third_guard_rank.py", HERE / "verify_front_word_rank.py", HERE / "verify_second_origin_image.py", HERE / "TWO_CARRY_PREREGISTRATION.md")
    receipt = {"verified": True, **result, "all_word_rank_proved": False, "all_onset_exclusion_proved": False,
               "representatives_closed": [], "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in ("two_carry_rank.json", "two_carry_validation.json", "third_guard_complete_input_1.json", "front_word_rank.json", "third_guard_counter_origins.json")}}
    (HERE / "two_carry_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"verified": True, **result, "negative_controls_rejected": len(negatives)}), flush=True)


if __name__ == "__main__":
    main()
