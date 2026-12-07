from __future__ import annotations

import hashlib
import json
from collections import deque
from pathlib import Path

from free_origin_image import machine as first_machine, START as FIRST_START, FINAL as FIRST_FINAL
from signed_refinement import save

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
START, FINAL = (0, 1, -1), (-1, -1, -1)


def deterministic_input():
    original = first_machine()
    states = sorted(original)
    ids = {s: i for i, s in enumerate(states)}
    edges = [[(b, ids[t]) for b, _, _, t in original[s]] for s in states]

    def epsilon(mask):
        todo = deque(i for i in range(len(states)) if mask >> i & 1)
        while todo:
            for a, t in edges[todo.popleft()]:
                if a == -1 and not mask >> t & 1:
                    mask |= 1 << t
                    todo.append(t)
        return mask

    def step(mask, a):
        target = 0
        for i in range(len(states)):
            if mask >> i & 1:
                for b, t in edges[i]:
                    if a == b:
                        target |= 1 << t
        return epsilon(target)

    return epsilon(1 << ids[FIRST_START]), ids[FIRST_FINAL], step


def machine():
    initial, terminal, step = deterministic_input()
    start = (0, 1, initial)
    reached, todo, edges = {start}, deque([start]), {START: [(-1, -1, -1, start)], FINAL: []}
    while todo:
        q, first, mask = s = todo.popleft()
        outgoing = []
        for a in range(3):
            target_mask = step(mask, a)
            if not target_mask or first and a == 0:
                continue
            b = 2 if q else int(a == 2)
            if first and b == 0:
                b = -1
            t = (q ^ int(a != 0), 0, target_mask)
            outgoing.append((b, a, -1, t))
            if t not in reached:
                reached.add(t)
                todo.append(t)
        if mask >> terminal & 1:
            for c in (0, 1):
                b = 2 if q else c
                if first and b == 0:
                    b = -1
                outgoing.append((b, -1, c, FINAL))
        edges[s] = outgoing
    return edges


def closure(edges, subset):
    result, todo = set(subset), deque(subset)
    while todo:
        for b, _, _, t in edges[todo.popleft()]:
            if b == -1 and t not in result:
                result.add(t)
                todo.append(t)
    return frozenset(result)


def advance(edges, subset, a):
    return closure(edges, {t for s in subset for b, _, _, t in edges[s] if b == a})


def member(edges, word):
    subset = closure(edges, {START})
    for a in word:
        subset = advance(edges, subset, a)
    return FINAL in subset


def compare(first, second):
    initial = (closure(first, {FIRST_START}), closure(second, {START}))
    todo, words = deque([initial]), {initial: ()}
    while todo:
        s, t = case = todo.popleft()
        if FIRST_FINAL in s and FINAL not in t:
            return {"languages_equal": False, "missing_core": list(words[case]),
                    "visited_pairs": len(words), "product_exploration_complete": False}
        for a in range(3):
            next_s, next_t = advance(first, s, a), advance(second, t, a)
            if not next_s:
                continue
            target = next_s, next_t
            if target not in words:
                words[target] = words[case] + (a,)
                todo.append(target)
    return {"languages_equal": True, "missing_core": None, "visited_pairs": len(words),
            "product_exploration_complete": True,
            "reachable_product": [[list(map(list, sorted(s))), list(map(list, sorted(t)))] for s, t in words]}


def main():
    edges = machine()
    probe = compare(first_machine(), edges)
    original = json.loads((HERE / "free_origin_image.json").read_text())
    classifications = []
    for name in ("first_image_refinement.json", "signed_refinement.json", "colored_image_rank.json"):
        data = json.loads((HERE / name).read_text())
        for model in data.get("colors", [data]):
            for c in model["basis"]:
                classifications.append({"artifact": name, "color": model.get("color"), "dual": c["word"],
                                        "in_second_image": member(edges, tuple(reversed(c["word"])))})
    for c in original["origin_controls"]:
        assert all(member(edges, tuple(w)) for w in c["canonical_cores"])
    sources = (Path(__file__), HERE / "free_origin_image.py", HERE / "PREREGISTRATION.md")
    data = {"machine": [[list(s), [[b, a, c, list(t)] for b, a, c, t in edges[s]]] for s in sorted(edges)],
            "comparison": probe, "canonical_origin_controls": original["origin_controls"],
            "prior_word_classifications": classifications, "all_onset_second_image_membership_necessary": True,
            "free_histories_are_actual_singleton_histories": False, "all_onset_exclusion_proved": False,
            "representatives_closed": [],
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    save(HERE / "second_origin_image.json", data)
    print(json.dumps({"states": len(edges), "edges": sum(map(len, edges.values())), "comparison": probe,
                      "admission": {name: [sum(c["in_second_image"] for c in classifications if c["artifact"] == name),
                                            sum(c["artifact"] == name for c in classifications)]
                                    for name in {c["artifact"] for c in classifications}}}), flush=True)


if __name__ == "__main__":
    main()
