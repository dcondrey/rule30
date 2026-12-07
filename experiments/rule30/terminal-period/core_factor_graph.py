"""Finite graph for eventual forbidden masks; normalization uses burn-in.

Expand masks only along paths avoiding the preceding exact factors. Every
omitted completion was already forbidden, so the resulting exact-factor
language equals avoidance of all masks and all original factors.
"""

from __future__ import annotations

import hashlib
import json
from collections import deque

import factor_graph as f


def fast_automaton(forbidden):
    trie = [{"text": "", "next": {}, "fail": 0, "terminal": False,
             "bad_ancestor": False}]
    for word in forbidden:
        state = 0
        for bit in word:
            if bit not in trie[state]["next"]:
                trie[state]["next"][bit] = len(trie)
                trie.append({"text": trie[state]["text"] + bit, "next": {},
                             "fail": 0, "terminal": False, "bad_ancestor": False})
            state = trie[state]["next"][bit]
        trie[state]["terminal"] = True
    complete = [{} for _ in trie]
    queue = deque()
    for bit in "01":
        child = trie[0]["next"].get(bit)
        complete[0][bit] = child or 0
        if child:
            queue.append(child)
    while queue:
        state = queue.popleft()
        node = trie[state]
        node["terminal"] |= trie[node["fail"]]["terminal"]
        for bit in "01":
            child = node["next"].get(bit)
            if child is None:
                complete[state][bit] = complete[node["fail"]][bit]
            else:
                complete[state][bit] = child
                trie[child]["fail"] = complete[node["fail"]][bit]
                trie[child]["bad_ancestor"] = node["terminal"] or node["bad_ancestor"]
                queue.append(child)
    safe = sorted((i for i, node in enumerate(trie)
                   if not node["terminal"] and not node["bad_ancestor"]),
                  key=lambda i: (len(trie[i]["text"]), trie[i]["text"]))
    index = {old: new for new, old in enumerate(safe)}
    states = [trie[i]["text"] for i in safe]
    edges = [{bit: index[t] for bit, t in complete[s].items() if t in index} for s in safe]
    return states, edges


def completions(mask, edges):
    stack, result, visited = [(0, "")], [], 0
    while stack:
        state, word = stack.pop()
        visited += 1
        if len(word) == len(mask):
            result.append(word)
            assert len(result) <= 100_000, "registered completion cap"
            continue
        for bit in ("01" if mask[len(word)] == "?" else mask[len(word)]):
            if bit in edges[state]:
                stack.append((edges[state][bit], word + bit))
    return sorted(result), visited


def cyclic_mask_hits(word, masks):
    extension = f.repeated(word, len(word) + max(map(len, masks)) - 1)
    return [{"mask": mask, "phase": phase} for mask in masks
            for phase in range(len(word))
            if all(bit == "?" or bit == extension[phase + i]
                   for i, bit in enumerate(mask))]


def main():
    core_path = f.HERE / "core-results.json"
    cores = json.loads(core_path.read_text())
    assert len(cores["records"]) == 24, "Core extraction must finish first"
    old = json.loads((f.HERE / "factor-results.json").read_text())
    masks = sorted({r["minimal_rho_assumptions"]["normalized_mask"]
                    for r in cores["records"]}, key=lambda s: (len(s), s))
    forbidden = list(old["forbidden_words"])
    expansion_rows = []
    for mask in masks:
        states, edges = fast_automaton(forbidden)
        extra, visited = completions(mask, edges)
        forbidden.extend(extra)
        expansion_rows.append({"mask": mask, "wildcards": mask.count("?"),
                               "new_completions": len(extra), "visited_nodes": visited})
        print(json.dumps(expansion_rows[-1]), flush=True)
    forbidden = sorted(set(forbidden), key=lambda s: (len(s), s))
    minimal = []
    for word in forbidden:
        if not any(other in word for other in minimal):
            minimal.append(word)
    states, edges = fast_automaton(minimal)
    # A slower independent prefix-suffix construction is affordable here.
    assert (states, edges) == f.automaton(minimal)
    positives = set(json.loads(f.SOURCE.read_text())["positive_tori"])
    summary, witnesses = [], []
    for comp in f.components(edges):
        allowed = set(comp)
        edge_count = sum(t in allowed for s in comp for t in edges[s].values())
        if edge_count < len(comp):
            continue
        branching = [s for s in comp if sum(t in allowed for t in edges[s].values()) > 1]
        summary.append({"states": len(comp), "edges": edge_count,
                        "branching_states": len(branching), "state_ids": comp})
        for start in branching:
            loops = [bit + f.path_to(target, start, edges, allowed)
                     for bit, target in edges[start].items() if target in allowed]
            for A, B in (loops, loops[::-1]):
                for k in range(5):
                    closed = A + B * k
                    word = f.necklace(f.root(closed))
                    if word in positives:
                        continue
                    assert not f.hits(word, minimal)
                    assert not cyclic_mask_hits(word, masks)
                    witnesses.append({"start_id": start, "start_suffix": states[start],
                                      "A": A, "B": B, "k": k, "closed_word": closed,
                                      "rho": word, "h": len(word), "m_period": 2 * len(word),
                                      "would_fire_diff420_if_realizable": 420 % (2 * len(word)) != 0})
                    break
    witnesses.sort(key=lambda w: (w["h"], w["rho"], len(w["A"]) + len(w["B"])))
    selected = witnesses[0] if witnesses else None
    if selected:
        start = selected["start_id"]
        selected["family_formula"] = "A B^k, k >= 0; loop return proves avoidance"
        for label in ("A", "B"):
            end, trace = f.walk(start, selected[label], edges)
            assert end == start
            selected[label + "_state_trace"] = trace
        selected["family_checks"] = []
        for k in [0, 1, 2, 3, 4, 10, 100]:
            word = selected["A"] + selected["B"] * k
            assert not f.hits(word, minimal) and not cyclic_mask_hits(word, masks)
            selected["family_checks"].append({"k": k, "length": len(word),
                                               "minimal_period": len(f.root(word))})
    regression = {"necklaces": 0, "killed": 0, "accepted": 0, "mismatches": 0}
    for record in old["regression_necklaces"]:
        word = record["rho"]
        accepted = not f.hits(word, minimal)
        by_masks = not f.hits(word, old["forbidden_words"]) and not cyclic_mask_hits(word, masks)
        assert accepted == by_masks
        regression["necklaces"] += 1
        regression["accepted" if accepted else "killed"] += 1
        regression["mismatches"] += accepted != record["accepted"]
    assert regression["mismatches"] == 0
    out = {"scope": "Necessary eventual restrictions only; no fresh-onset or realization claim",
           "core_results_sha256": hashlib.sha256(core_path.read_bytes()).hexdigest(),
           "max_required_burn_in_rho_samples": max(r["minimal_rho_assumptions"]["span"][0]
                                                    for r in cores["records"]),
           "distinct_masks": len(masks), "masks": masks, "expansion_rows": expansion_rows,
           "expanded_factor_count_before_redundancy": len(forbidden),
           "minimal_factor_count": len(minimal), "minimal_factors": minimal,
           "automaton_states": len(states), "automaton_edges": sum(map(len, edges)),
           "recurrent_components": summary, "candidate_killed": bool(witnesses),
           "selected_pumping_witness": selected, "regression": regression,
           "original_graph_witness_mask_hits": cyclic_mask_hits(old["selected_pumping_witness"]["rho"], masks),
           "automaton": [{"state": s, "suffix": states[s], "edges": edges[s]} for s in range(len(states))]}
    (f.HERE / "core-factor-results.json").write_text(json.dumps(out, indent=2) + "\n")
    compact = {key: value for key, value in out.items() if key not in ("automaton", "minimal_factors")}
    compact["recurrent_components"] = [{k: v for k, v in row.items() if k != "state_ids"} for row in summary]
    print(json.dumps(compact, indent=2))


if __name__ == "__main__":
    main()
