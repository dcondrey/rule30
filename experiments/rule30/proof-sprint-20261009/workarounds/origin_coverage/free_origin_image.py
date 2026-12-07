from __future__ import annotations

import hashlib
import json
import sys
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT/"experiments/rule30"))
from period3_active_core import quotient_step
from period3_signature import signature
from left_guard import invalid_core, left_step
from itertools import product as finite_product

START, FINAL = (-1, 0, 0), (-2, 0, 0)


def machine():
    rows = [(START, -1, 1, -1, (1, 0, 1)), (START, -1, -1, 0, FINAL),
            (START, 1, 2, -1, (1, 0, 2)), (START, 1, -1, 1, FINAL)]
    reached, todo = {(1, 0, 1), (1, 0, 2)}, deque([(1, 0, 1), (1, 0, 2)])
    while todo:
        q, i1, i2 = source = todo.popleft()
        for a in range(3):
            if invalid_core((i1, i2, a)):
                continue
            b = 2 if q else int(a == 2)
            target = (q ^ int(a != 0), i2, a)
            rows.append((source, b, a, -1, target))
            if target not in reached:
                reached.add(target)
                todo.append(target)
        for c in range(2):
            rows.append((source, 2 if q else c, -1, c, FINAL))
    edges = {s: [] for s in reached | {START, FINAL}}
    for source, out, a, c, target in rows:
        edges[source].append((out, a, c, target))
    return edges


def closure(edges, states):
    reached, todo = set(states), deque(states)
    while todo:
        for b, a, c, target in edges[todo.popleft()]:
            if b == -1 and target not in reached:
                reached.add(target)
                todo.append(target)
    return frozenset(reached)


def member(edges, word):
    subset = closure(edges, {START})
    for a in word:
        subset = closure(edges, {t for s in subset for b,_,_,t in edges[s] if b == a})
    return FINAL in subset


def inclusion(edges):
    initial = (START, closure(edges, {START}))
    reached, todo, parent = {initial}, deque([initial]), {initial: None}
    while todo:
        state = todo.popleft()
        context, subset = state
        if FINAL not in subset:
            word, current = [], state
            while current != initial:
                current, a = parent[current]
                word.append(a)
            return reached, tuple(reversed(word))
        for a in range(3):
            if context == START:
                if a == 0:
                    continue
                following = (0, 0, a)
            else:
                if invalid_core(context[1:]+(a,)):
                    continue
                following = (0, context[2], a)
            target_set = {t for s in subset for b, _, _, t in edges[s] if b == a}
            target = (following, closure(edges, target_set))
            if target not in reached:
                reached.add(target)
                parent[target] = (state, a)
                todo.append(target)
    return reached, None


def predecessor(edges, word):
    initial = (0, START)
    todo, parent = deque([initial]), {initial: None}
    while todo:
        i, source = current = todo.popleft()
        if i == len(word) and source == FINAL:
            inputs, center, path = [], None, []
            while current != initial:
                previous, edge = parent[current]
                path.append([list(previous[1]), *edge[:3], list(edge[3])])
                b, a, c, _ = edge
                if a >= 0:
                    inputs.append(a)
                if c >= 0:
                    assert center is None
                    center = c
                current = previous
            core = tuple(reversed(inputs))
            assert center is not None and quotient_step(core, center) == word
            return core, center, list(reversed(path))
        for edge in edges[source]:
            b, a, c, target = edge
            if b == -1:
                j = i
            elif i < len(word) and b == word[i]:
                j = i+1
            else:
                continue
            following = (j, target)
            if following not in parent:
                parent[following] = (current, edge)
                todo.append(following)
    raise AssertionError("the output word has no legal predecessor")


def origin_control(edges, core):
    word, backward, centers, paths = core, [core], [], []
    while word:
        previous, c, path = predecessor(edges, word)
        assert signature(previous).bit_length()+1 == signature(word).bit_length()
        centers.append(c)
        paths.append(path)
        backward.append(previous)
        word = previous
    forward, history = tuple(reversed(backward)), tuple(reversed(centers))
    rows = [signature(w) for w in forward]
    assert len(history) == signature(core).bit_length()
    for i, c in enumerate(history):
        assert quotient_step(forward[i], c) == forward[i+1]
        assert left_step(rows[i], c) == rows[i+1]
    return {"core": list(core), "word_chain": [list(w) for w in forward],
            "free_center_history": list(history), "left_rows_hex": [hex(z) for z in rows],
            "inverse_paths": list(reversed(paths)), "actual_singleton_history": False}


def main():
    edges = machine()
    product, missing = inclusion(edges)
    print(json.dumps({"machine_states": len(edges), "machine_edges": sum(map(len, edges.values())),
                      "inclusion_states": len(product), "missing_core": missing}), flush=True)
    controls = []
    guard = json.loads((HERE/"left_guard.json").read_text())
    for case in guard["origin_controls"]:
        T = case["onset"]
        history = [int(z,16) for z in case["complete_singleton_history_hex"][:T+1]]
        center = [z >> t & 1 for t,z in enumerate(history[:-1])]
        center += [0,0,1,1]*16
        word, words, rows = (), [[]], [0]
        for c in center:
            word = quotient_step(word,c)
            assert member(edges,word)
            words.append(list(word))
            rows.append(signature(word))
        assert words[:T+1] == case["actual_origin_cores"]
        assert words[T:] == case["driven_left_cores"]
        controls.append({"onset":T,"complete_H_T_hex":[hex(z) for z in history],
                         "center_history":center,"canonical_cores":words,
                         "left_rows_hex":[hex(z) for z in rows],"infinite_center_compatibility":False})
    classifications = []
    for name in ("coupled_image_rank.json","signed_refinement.json"):
        for c in json.loads((HERE/name).read_text())["basis"]:
            core = tuple(reversed(c["word"]))
            classifications.append({"artifact":name,"dual":c["word"],"in_first_image":member(edges,core)})
    missing_physical = []
    if missing is not None:
        width = signature(missing).bit_length()
        for suffix in finite_product((0,1),repeat=width-1):
            history,rows = (1,)+suffix,[0]
            for c in history:
                rows.append(left_step(rows[-1],c))
            assert rows[-1] != signature(missing)
            missing_physical.append({"center_history":list(history),"left_rows_hex":[hex(z) for z in rows]})
    data = {"machine": [[list(s), [[b,a,c,list(t)] for b,a,c,t in edges[s]]] for s in sorted(edges)],
            "product_states": [[list(c), [list(s) for s in sorted(subset)]]
                               for c,subset in sorted(product)],
            "missing_core": None if missing is None else list(missing),
            "free_origin_language_equals_Phi_zero": missing is None,
            "origin_controls": controls, "free_histories_are_actual_singleton_histories": False,
            "prior_word_classifications":classifications,"missing_signature_hex":None if missing is None else hex(signature(missing)),
            "width_exhaustive_missing_signature_controls":missing_physical,
            "all_onset_first_image_membership_necessary":True,
            "all_onset_exclusion_proved": False, "representatives_closed": []}
    sources = (Path(__file__), HERE/"left_guard.py", HERE/"PREREGISTRATION.md",
               ROOT/"experiments/rule30/period3_active_core.py", ROOT/"experiments/rule30/period3_signature.py")
    data["source_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    (HERE/"free_origin_image.json").write_text(json.dumps(data,indent=2)+"\n")
    print(json.dumps({"free_language_equality_candidate":missing is None,"finite_origin_controls":len(controls),
                      "missing_signature_width_controls":len(missing_physical)}),flush=True)


if __name__ == "__main__":
    main()
