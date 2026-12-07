from __future__ import annotations

import copy
import hashlib
import json
from collections import deque
from pathlib import Path

from verify_coverage import reject
from verify_free_origin_image import machine as first_machine, member as first_member, closure as first_closure
from verify_free_origin_image import START as FIRST_START, FINAL as FIRST_FINAL, check_controls

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
START, FINAL = (0, 1, -1), (-1, -1, -1)


def machine():
    input_edges = first_machine()
    states = sorted(input_edges)
    index = {s: i for i, s in enumerate(states)}
    unpack = lambda mask: {s for s in states if mask >> index[s] & 1}
    pack = lambda subset: sum(1 << index[s] for s in subset)
    initial = pack(first_closure(input_edges, {FIRST_START}))
    active = (0, 1, initial)
    edges = {START: [(-1, -1, -1, active)], FINAL: []}
    reached, todo = {active}, deque([active])
    output_table = ((0, 0, 1), (2, 2, 2))
    while todo:
        q, first, mask = source = todo.popleft()
        subset = unpack(mask)
        outgoing = []
        for a in range(3):
            if first and not a:
                continue
            target_subset = first_closure(input_edges, {t for s in subset for b, _, _, t in input_edges[s] if b == a})
            if not target_subset:
                continue
            b = output_table[q][a]
            if first and not b:
                b = -1
            target = (q ^ int(a in (1, 2)), 0, pack(target_subset))
            outgoing.append((b, a, -1, target))
            if target not in reached:
                reached.add(target)
                todo.append(target)
        if FIRST_FINAL in subset:
            for c in (0, 1):
                output = 2 if q else c
                if first and not output:
                    output = -1
                outgoing.append((output, -1, c, FINAL))
        edges[source] = outgoing
    return edges


def closure(edges, subset):
    result, todo = set(subset), deque(subset)
    while todo:
        for a, _, _, t in edges[todo.popleft()]:
            if a == -1 and t not in result:
                result.add(t)
                todo.append(t)
    return frozenset(result)


def member(edges, word):
    subset = closure(edges, {START})
    for a in word:
        subset = closure(edges, {t for s in subset for b, _, _, t in edges[s] if b == a})
    return FINAL in subset


def check_machine(data):
    edges = machine()
    expected = [[list(s), [[b, a, c, list(t)] for b, a, c, t in edges[s]]] for s in sorted(edges)]
    assert data["machine"] == expected
    probe = data["comparison"]
    assert probe["languages_equal"] is False and probe["product_exploration_complete"] is False
    core = tuple(probe["missing_core"])
    assert first_member(first_machine(), core) and not member(edges, core)
    assert member(edges, ()) and data["all_onset_second_image_membership_necessary"] is True
    return edges


def controls(data, edges):
    count = check_controls({"origin_controls": data["canonical_origin_controls"], "prior_word_classifications": []}, first_machine())
    for c in data["canonical_origin_controls"]:
        assert all(member(edges, tuple(w)) for w in c["canonical_cores"])
    for c in data["prior_word_classifications"]:
        assert c["in_second_image"] == member(edges, tuple(reversed(c["dual"])))
    return count


def scope(data):
    assert data["all_onset_exclusion_proved"] is False and data["representatives_closed"] == []
    assert data["free_histories_are_actual_singleton_histories"] is False


def main():
    data = json.loads((HERE / "second_origin_image.json").read_text())
    for name, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    scope(data)
    edges = check_machine(data)
    count = controls(data, edges)
    negatives = []

    def bad_case(name, bad, check):
        reject(check, bad)
        negatives.append(name)

    bad = copy.deepcopy(data)
    next(row for row in bad["machine"] if tuple(row[0]) == START)[1] = []
    bad_case("complete second-image machine edge list omitted", bad, check_machine)
    bad = copy.deepcopy(data)
    bad["comparison"]["missing_core"] = [1]
    bad_case("second-image missing word replaced by reachable core", bad, check_machine)
    bad = copy.deepcopy(data)
    bad["comparison"]["languages_equal"] = True
    bad_case("proper second-image language promoted to equality", bad, check_machine)
    bad = copy.deepcopy(data)
    bad["prior_word_classifications"][0]["in_second_image"] ^= True
    bad_case("rank counterword second-image membership altered", bad, lambda d: controls(d, edges))
    bad = copy.deepcopy(data)
    bad["canonical_origin_controls"][0]["left_rows_hex"][2] = "0x0"
    bad_case("second-image proof drops evolving full physical left row", bad, lambda d: controls(d, edges))
    bad = copy.deepcopy(data)
    bad["all_onset_exclusion_proved"] = True
    bad_case("necessary second image promoted to coverage", bad, scope)
    bad = copy.deepcopy(data)
    bad["free_histories_are_actual_singleton_histories"] = True
    bad_case("second-image free origins relabelled singleton origins", bad, scope)
    sources = (Path(__file__), HERE / "verify_free_origin_image.py", HERE / "verify_left_rank.py",
               HERE / "verify_coverage.py", HERE / "RESULTS.md", HERE / "PREREGISTRATION.md")
    receipt = {"verified": True, "second_image_proper": True, "necessary_all_onset_second_image_proved": True,
               "machine_states": len(edges), "machine_edges": sum(map(len, edges.values())),
               "missing_core": data["comparison"]["missing_core"], "canonical_origin_core_controls": count,
               "word_admission": {name: [sum(c["in_second_image"] for c in data["prior_word_classifications"] if c["artifact"] == name),
                                         sum(c["artifact"] == name for c in data["prior_word_classifications"])]
                                  for name in {c["artifact"] for c in data["prior_word_classifications"]}},
               "all_onset_exclusion_proved": False, "representatives_closed": [],
               "negative_controls_rejected": len(negatives), "negative_controls": negatives,
               "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},
               "artifact_sha256": {"second_origin_image.json": hashlib.sha256((HERE / "second_origin_image.json").read_bytes()).hexdigest()}}
    (HERE / "second_origin_image_verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({k: receipt[k] for k in ("verified", "machine_states", "machine_edges", "missing_core",
                                            "canonical_origin_core_controls", "word_admission", "negative_controls_rejected")}))


if __name__ == "__main__":
    main()
