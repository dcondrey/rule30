from __future__ import annotations

import hashlib
import json
from collections import Counter
from fractions import Fraction
from pathlib import Path

from front_word_rank import recognizer
from verification_compression import eliminate_zero_interiors
from verify_coupled_image_rank import domain
from verify_front_word_rank import recognizer as verify_front
from verify_left_rank import INV, PREFIXES, dual, rank, word_inverse
from verify_second_origin_image import machine, member
from verify_third_guard_rank import head
from verify_two_carry_rank import automaton

HERE = Path(__file__).resolve().parent


def replay(word, case, values, front, origin, control_domain):
    f, s, p, r = case
    cones, stable, predecessors, controls = control_domain
    if s not in stable or (s, p) not in controls or cones[s, r] != p or f not in predecessors[s]:
        raise ValueError("unlawful control or predecessor")
    word = tuple(word)
    if word[:4] != PREFIXES[f] or not word[-1] or rank(word)[0]:
        raise ValueError("invalid normalized grammar or prefix")
    if not member(origin, tuple(reversed(word))):
        raise ValueError("not in the independently reconstructed origin language")
    d, e, g = s & 1, p & 1, head(p)
    initial_mask, terminal_bit, advance = automaton()
    q2, section = word_inverse(PREFIXES[d], 15 * e)
    q3, _ = word_inverse(PREFIXES[e] + section, 15 * g)
    current = (15 * d, q2, 3, 3, initial_mask, front["initial"], q3)
    initial = current
    rows = []

    def accepting(state):
        return (state[0] == state[1] == state[-1] == 0 and state[3] in (1, 2)
                and state[2:4] != (2, 2) and state[4] >> terminal_bit & 1
                and front["accepting"][state[5]])

    def weight(control, q, a):
        return values.get(("weight", control, q, a), Fraction(0))

    for i, a in enumerate(word, 1):
        if (current[3] in (0, 1) and a == 1) or current[2:4] + (a,) == (2, 2, 0):
            raise ValueError("forbidden interior transition")
        q1, b = INV[a, current[0]]
        q2, c = INV[b, current[1]]
        q3, _ = INV[c, current[-1]]
        target = (q1, q2, current[3], a, advance(current[4], a), front["edges"][current[5]][a], q3)
        if not target[4]:
            raise ValueError("origin transition has no run")
        before, after = weight(s, current[0], a), weight(p, current[1], b)
        rows.append({"i": i, "a": a, "b": b, "c": c, "source": current, "target": target,
                     "before_weight": str(before), "after_weight": str(after),
                     "cost": str(after - before), "accepting": bool(accepting(target))})
        current = target
    if not accepting(current):
        raise ValueError("path is not accepting")
    chain, branches = [word], []
    for expected in (d, e, g):
        result = dual(chain[-1])
        if result is None or result[0] != expected:
            raise ValueError("normalized dual guard disagrees")
        branches.append(result[0])
        chain.append(result[1])
    _, section = word_inverse(word, 15 * d)
    if PREFIXES[d] + section != chain[1] + (0, 0):
        raise ValueError("normalization boundary is not exactly two zeros")
    q, insertion = 15 * e, []
    for a in PREFIXES[d]:
        next_q, b = INV[a, q]
        insertion.append({"q": q, "a": a, "next_q": next_q, "cost": str(weight(p, q, a))})
        q = next_q
    offset = values["offset", p] - values["offset", s]
    terminal = -2 * weight(p, 0, 0)
    total = offset + sum(Fraction(row["cost"]) for row in insertion + rows) + terminal

    def rank_value(control, letters):
        q, value = 15 * (control & 1), values["offset", control]
        for a in letters:
            value += weight(control, q, a)
            q, _ = INV[a, q]
        if q:
            raise ValueError("nonzero final rank carry")
        return value

    direct = rank_value(p, chain[1]) - rank_value(s, word)
    if direct != total:
        raise ValueError("boundary sum differs from direct rank evaluation")
    return {"case": case, "word": word, "chain": chain, "branches": branches,
            "initial": initial, "terminal_origin_bit": terminal_bit, "path": rows,
            "insertion": insertion, "offset_difference": str(offset), "terminal_cost": str(terminal),
            "difference": str(total), "bound": -int(d == 0 and e == 1), "accepting": True}


def main():
    front = recognizer(1)
    verify_front(front)
    control_domain = domain(json.loads((HERE / "carry_width.json").read_text()))
    origin = machine()
    point = json.loads((HERE / "sparse_quotient.json").read_text())
    support = {tuple(key) for key in point["support"]}
    keys = []
    for s in sorted(control_domain[1]):
        keys.append(("offset", s))
        keys.extend(("weight", s, q, a) for q in range(16) for a in range(3)
                    if ("weight", s, q, a) in support)
    raw = point["quotient_solver"]["values"]
    if len(raw) != len(keys) + point["quotient_components"]:
        raise ValueError("saved candidate variable count changed")
    values = dict(zip(keys, map(Fraction, raw[:len(keys)])))
    word = tuple(map(int, "200212020022221212121"))
    witness = replay(word, [1, 42, 34, 15], values, front, origin, control_domain)
    if witness["difference"] != "1" or witness["bound"] != 0:
        raise ValueError("witness does not have the stated strict violation")
    path = witness["path"][4:]
    if any(row["accepting"] for row in path[:-1]):
        raise ValueError("a purported zero interior is a terminal portal")
    if any(key[1] in (42, 34) for key in support):
        raise ValueError("constant-control argument does not apply to this support")
    edges = [[(i + 1, Fraction(row["cost"]), row["a"])] for i, row in enumerate(path)] + [[]]
    compressed = eliminate_zero_interiors(edges, [0], [len(path)])
    if compressed["portals"] != [0, len(path)] or len(compressed["edges"][0]) != 1:
        raise ValueError("unexpected compressed witness path")
    lift = compressed["lifts"][0][0]
    if tuple(edge[-1] for edge in lift) != word[4:] or sum(edge[2] for edge in lift) != 0:
        raise ValueError("compressed edge has an invalid original lift")
    witness["compression"] = {"entry": path[0]["source"], "exit": path[-1]["target"],
                              "removed_state_indices": list(range(5, 21)),
                              "edge_cost": "0", "lift_letters": word[4:],
                              "all_original_path_states_distinct": len({tuple(row["source"]) for row in path}
                                                                       | {tuple(path[-1]["target"])}) == len(path) + 1,
                              "full_case_cost_set": "{psi_34 - psi_42}", "point_cost_set": ["1"]}
    (HERE / "witness_structure_path.json").write_text(json.dumps(witness, indent=2) + "\n")
    frozen = json.loads((HERE / "witness_structure_cycle_input.json").read_text())
    checks, coefficients, bound = [], Counter(), 0
    for f, s, p, r, letters in frozen["cases"]:
        if any(key[1] in (s, p) for key in support):
            raise ValueError("an obstruction edge uses a supported control")
        checked = replay(letters, [f, s, p, r], values, front, origin, control_domain)
        if any(Fraction(row["cost"]) for row in checked["path"] + checked["insertion"]):
            raise ValueError("an obstruction passage is not identically zero internally")
        coefficients[p] += 1
        coefficients[s] -= 1
        bound += checked["bound"]
        checked["symbolic_inequality"] = {"positive_offset": p, "negative_offset": s,
                                          "bound": checked["bound"]}
        checks.append(checked)
    if any(coefficients.values()) or bound != -1:
        raise ValueError("the proposed symbolic contradiction does not telescope to 0 <= -1")
    if any(checks[i]["case"][2] != checks[(i + 1) % len(checks)]["case"][1] for i in range(len(checks))):
        raise ValueError("control inequalities do not form the stated circuit")
    sources = ("verify_witness_structure.py", "verification_compression.py", "witness_structure_cycle_input.json",
               "sparse_quotient.json", "carry_width.json", "moving_front.json", "verify_left_rank.py",
               "verify_second_origin_image.py", "verify_front_word_rank.py", "verify_two_carry_rank.py")
    result = {"verified": True, "frozen_support_infeasible": True, "case_count": len(checks),
              "symbolic_sum_coefficients": {}, "symbolic_sum_bound": bound,
              "farkas_multipliers": [1] * len(checks), "checks": checks,
              "word_cycle_or_physical_orbit_claimed": False, "all_onset_exclusion_proved": False,
              "source_sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in sources}}
    (HERE / "witness_structure_obstruction.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ("checks", "source_sha256")}), flush=True)


if __name__ == "__main__":
    main()
