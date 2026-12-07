from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path

from verify_coverage import reject, full_step
from verify_coupled_image_rank import domain
from verify_front_word_rank import recognizer
from verify_left_rank import INV, PREFIXES, dual, sig
from verify_moving_front import high
from verify_second_origin_image import machine, member
from verify_third_guard_rank import head, full_control
from verify_two_carry_rank import cycle_checker

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]


def inverse(a, q, width):
    out = 0
    for j in range(width):
        recovered = (q >> j & 1) ^ int(a != 0)
        out |= recovered << j
        a = 2 if recovered else int(a == 2)
    return out, a


@lru_cache(maxsize=None)
def physical_signature(word):
    return sig(tuple(reversed(word)))


def features(word, width):
    q, counts = physical_signature(tuple(word)) & ((1 << width) - 1), Counter()
    for a in word:
        counts[q, a] += 1
        q, _ = inverse(a, q, width)
    assert q == 0
    return counts


def rows_for(data, frozen, trial, D):
    width, mask = trial["width"], (1 << trial["width"]) - 1
    assert width in range(4, 8)
    cones, stable, pred, edges = domain(data)
    controls = {(s, p): min(r for (t, r), q in cones.items() if (t, q) == (s, p)) for s, p in edges}
    keys = []
    for s in sorted(stable):
        keys.append(("offset", s))
        keys.extend(("weight", s, q, a) for q, a in product(range(1 << width), range(3)))
    indices = {key: i for i, key in enumerate(keys)}
    rows, bounds, labels = [], [], []

    def row(terms, bound, label):
        rows.append(sorted((indices[k], int(v)) for k, v in terms.items() if v))
        bounds.append(bound)
        labels.append(label)

    verify_cycle = cycle_checker(D)
    for i, c in enumerate(frozen["live_cycles"]):
        assert cones[c["s"], c["r"]] == c["p"] and c["f"] in pred[c["s"]]
        terms = Counter()
        for (_, s, q1, q2, a), coefficient in verify_cycle(c).items():
            terms["weight", s, (q1 + 16 * q2) & mask, a] += coefficient
        row(terms, 0, ("live_cycle", i, c["f"], c["s"], c["p"], c["r"]))
    for key in keys:
        if key[0] == "weight":
            row({key: -1}, 0, ("nonnegative", *key[1:]))
    language = machine()
    for i, c in enumerate(frozen["basis"]):
        u, v = tuple(c["word"]), tuple(c["following"])
        first, second = dual(u), dual(v)
        assert first is not None and second is not None
        third = dual(second[1])
        assert third is not None
        d, e, g = first[0], second[0], third[0]
        assert first[1] == v and c["branches"] == [d, e] and c["third_branch"] == g
        f = PREFIXES.index(u[:4])
        physical = physical_signature(u)
        assert len(u) >= 9 and physical.bit_length() % 4 == 1 and high(physical) == 379
        assert member(language, tuple(reversed(u)))
        before, after = features(u, width), features(v, width)
        for s, p in sorted(edges):
            if f not in pred[s] or (s & 1, p & 1, head(p)) != (d, e, g):
                continue
            terms = Counter({("offset", p): 1})
            terms["offset", s] -= 1
            for (q, a), n in after.items():
                terms["weight", p, q, a] += n
            for (q, a), n in before.items():
                terms["weight", s, q, a] -= n
            row(terms, -int(d == 0 and e == 1), ("transition", i, f, s, p, controls[s, p]))
    digest = hashlib.sha256(json.dumps({"variables": keys, "rows": rows, "rhs": bounds}, separators=(",", ":")).encode()).hexdigest()
    assert digest == trial["model_sha256"]
    assert len(rows) == trial["inequalities"] and len(keys) == trial["variables"]
    return keys, rows, bounds, labels


def verify_point(trial, keys, rows, bounds, labels):
    assert trial["status"] in ("exact_feasible", "exact_infeasible", "unresolved")
    if trial["status"] == "exact_feasible":
        values = list(map(Fraction, trial["values"]))
        assert len(values) == len(keys)
        assert all(sum(values[j] * a for j, a in row) <= b for row, b in zip(rows, bounds))
        lower = min(v for k, v in zip(keys, values) if k[0] == "offset")
        assert lower == Fraction(trial["uniform_all_word_lower_bound"])
        assert all(v >= 0 for k, v in zip(keys, values) if k[0] == "weight")
        return {"status": trial["status"], "uniform_all_word_lower_bound": str(lower)}
    if trial["status"] == "exact_infeasible":
        total, bound = Counter(), Fraction(0)
        for term in trial["witness"]:
            i, w = term["row"], Fraction(term["weight"])
            assert w > 0 and tuple(term["label"]) == labels[i]
            for j, a in rows[i]:
                total[j] += w * a
            bound += w * bounds[i]
        assert all(v == 0 for v in total.values()) and bound < 0
        assert bound == Fraction(trial["bound"])
        return {"status": trial["status"], "bound": str(bound)}
    assert "values" not in trial and "witness" not in trial
    return {"status": "unresolved"}


def scope(data):
    assert data["residue"] == 1 and data["finite_masters_only"] is True
    assert data["all_word_rank_proved"] is False and data["all_onset_exclusion_proved"] is False
    assert data["representatives_closed"] == []


def checks(data, frozen):
    scope(data)
    assert len(frozen["basis"]) == 364 and len(frozen["live_cycles"]) == 346
    assert len({tuple(c["word"]) for c in frozen["basis"]}) == 364
    assert [r["width"] for r in data["results"]] == [4, 5, 6, 7]
    local = 0
    for width, a, q1, q2 in product(range(4, 9), range(3), range(16), range(16)):
        r1, b = INV[a, q1]
        r2, _ = INV[b, q2]
        assert inverse(a, (q1 + 16 * q2) & ((1 << width) - 1), width)[0] == (r1 + 16 * r2) & ((1 << width) - 1)
        local += 1
    front = json.loads((HERE / "front_word_rank.json").read_text())
    D = next(c["recognizer"] for c in front["results"] if c["residue"] == 1)
    recognizer(D)
    results, models = [], []
    for trial in data["results"]:
        model = rows_for(data, frozen, trial, D)
        results.append({"width": trial["width"], "variables": len(model[0]), "exact_inequalities": len(model[1]),
                        **verify_point(trial, *model)})
        models.append(model)
    return {"local_projection_transitions": local, "finite_basis_words": 364,
            "complete_pump_cycles": 346, "results": results}, models, D


def counter_checks(data, validation, D, history):
    assert validation["width"] == 4 and validation["residue"] == 1
    assert validation["producer_all_word_descent"] is False
    assert validation["all_word_rank_proved"] is False and validation["all_onset_exclusion_proved"] is False
    assert validation["representatives_closed"] == []
    c = validation["counterexample"]
    assert c is not None
    f, s, p, r = [c[k] for k in ("f", "s", "p", "r")]
    cones, stable, pred, _ = domain(data)
    assert cones[s, r] == p and f in pred[s]
    u, v = tuple(c["word"]), tuple(c["following"])
    assert u[:4] == PREFIXES[f] and len(u) >= 9
    physical = physical_signature(u)
    assert physical.bit_length() % 4 == 1 and high(physical) == 379
    assert member(machine(), tuple(reversed(u)))
    full_control(c, validation["complete_three_guard_control"])
    if c["live_cycle"] is not None:
        cycle_checker(D)(c["live_cycle"])
    gains = []
    for trial in data["results"]:
        keys = []
        for t in sorted(stable):
            keys.append(("offset", t))
            keys.extend(("weight", t, q, a) for q, a in product(range(1 << trial["width"]), range(3)))
        x = dict(zip(keys, map(Fraction, trial["values"])))
        before, after = features(u, trial["width"]), features(v, trial["width"])
        gain = x["offset", p] - x["offset", s]
        gain += sum(n * x["weight", p, q, a] for (q, a), n in after.items())
        gain -= sum(n * x["weight", s, q, a] for (q, a), n in before.items())
        bound = -int(s & 1 == 0 and p & 1 == 1)
        if trial["width"] == 4:
            assert gain == Fraction(c["difference"]) > c["bound"] == bound
        gains.append({"width": trial["width"], "gain": str(gain), "bound": bound, "this_point_rejected": gain > bound})
    assert history[0] == 1 and all(full_step(z, t) == history[t + 1] for t, z in enumerate(history[:-1]))
    h = physical.bit_length()
    assert h < len(history)
    actual_left = sum((history[h] >> j & 1) << (h - 1 - j) for j in range(h))
    actual_right = history[h] >> (h + 1)
    assert actual_left != physical and actual_right != s + 128 * r
    return {"word_length": len(u), "unique_singleton_clock": h, "all_width_exact_gains": gains,
            "counter_excluded_from_actual_singleton_left": True,
            "counter_excluded_from_actual_singleton_right": True,
            "independent_complete_physical_updates": 12}


def main():
    data = json.loads((HERE / "carry_width.json").read_text())
    frozen = json.loads((HERE / "carry_width_input.json").read_text())
    for name, expected in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    for name, expected in data["artifact_sha256"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == expected
    assert hashlib.sha256((HERE / frozen["source_checkpoint"]).read_bytes()).hexdigest() == frozen["checkpoint_sha256"]
    result, models, D = checks(data, frozen)
    validation = json.loads((HERE / "carry_width_validation.json").read_text())
    for name, expected in validation["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    for name, expected in validation["artifact_sha256"].items():
        assert hashlib.sha256((HERE / name).read_bytes()).hexdigest() == expected
    origins = json.loads((HERE / "third_guard_counter_origins.json").read_text())
    history = [int(z, 16) for z in origins["complete_singleton_H_hex"]]
    result["counter_validation"] = counter_checks(data, validation, D, history)
    negatives = []
    bad = copy.deepcopy(data["results"][0])
    first_weight = next(i for i, k in enumerate(models[0][0]) if k[0] == "weight")
    bad["values"][first_weight] = "-1"
    reject(lambda v: verify_point(v, *models[0]), bad)
    negatives.append("negative projected weight")
    bad = copy.deepcopy(data["results"][0])
    bad["uniform_all_word_lower_bound"] = "1"
    reject(lambda v: verify_point(v, *models[0]), bad)
    negatives.append("false uniform lower bound")
    bad = copy.deepcopy(data["results"][0])
    bad["model_sha256"] = "0" * 64
    reject(lambda v: rows_for(data, frozen, v, D), bad)
    negatives.append("projected rational model digest altered")
    bad = copy.deepcopy(data["results"][0])
    bad["width"] = 5
    reject(lambda v: rows_for(data, frozen, v, D), bad)
    negatives.append("projected carry width altered")
    bad = copy.deepcopy(frozen)
    bad["basis"].pop()
    reject(lambda v: rows_for(data, v, data["results"][0], D), bad)
    negatives.append("retained full word omitted")
    bad = copy.deepcopy(frozen["live_cycles"][0])
    bad["edges"][0][0][-1] ^= 1
    reject(cycle_checker(D), bad)
    negatives.append("third carry in closed pump altered")
    bad = copy.deepcopy(data)
    bad["right_cones"][0]["p"] ^= 1
    reject(domain, bad)
    negatives.append("legal original-rule control altered")
    bad = copy.deepcopy(data)
    bad["all_word_rank_proved"] = True
    reject(scope, bad)
    negatives.append("finite master promoted to universal descent")
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    reject(scope, bad)
    negatives.append("finite master promoted to all-onset closure")
    bad = copy.deepcopy(validation)
    bad["counterexample"]["difference"] = "0"
    reject(lambda v: counter_checks(data, v, D, history), bad)
    negatives.append("complete-domain counter gain altered")
    bad = copy.deepcopy(validation)
    bad["complete_three_guard_control"]["full_rows_hex"][12] = "0x0"
    reject(lambda v: counter_checks(data, v, D, history), bad)
    negatives.append("full twelve-step original-rule control altered")
    bad = copy.deepcopy(validation)
    bad["counterexample"]["word"][4] = (bad["counterexample"]["word"][4] + 1) % 3
    reject(lambda v: counter_checks(data, v, D, history), bad)
    negatives.append("complete counterword altered")
    bad = list(history)
    bad[result["counter_validation"]["unique_singleton_clock"]] ^= 1
    reject(lambda v: counter_checks(data, validation, D, v), bad)
    negatives.append("complete actual singleton origin altered")
    sources = (Path(__file__), HERE / "verify_two_carry_rank.py", HERE / "verify_left_rank.py",
               HERE / "verify_coupled_image_rank.py", HERE / "verify_front_word_rank.py",
               HERE / "verify_second_origin_image.py", HERE / "verify_third_guard_rank.py",
               HERE / "CARRY_WIDTH_PREREGISTRATION.md", HERE / "CARRY_COUNTERTRANSFER_PREREGISTRATION.md")
    receipt = {"verified": True, **result, "negative_controls_passed": negatives,
               "negative_controls_rejected": len(negatives),
               "all_word_rank_proved": False, "all_onset_exclusion_proved": False, "representatives_closed": [],
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                                   for name in ("carry_width.json", "carry_width_input.json", "carry_width_validation.json",
                                                "front_word_rank.json", "third_guard_counter_origins.json")}}
    (HERE / "carry_width_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"verified": True, "widths": [r["width"] for r in result["results"]],
                      "statuses": [r["status"] for r in result["results"]], "negative_controls": len(negatives),
                      "counter_validation": result["counter_validation"]}))


if __name__ == "__main__":
    main()
