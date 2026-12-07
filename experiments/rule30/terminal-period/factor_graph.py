"""Analyze the registered finite-factor candidate without extending a census.

Only the already classified primitive necklaces h <= 15 are enumerated.
The all-period test is a finite prefix-suffix graph of the saved obstructions.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "ladder-rung2" / "periodic-neighbor-results.json"


def root(word):
    return next(word[:d] for d in range(1, len(word) + 1)
                if len(word) % d == 0 and word == word[:d] * (len(word) // d))


def necklace(word):
    return min(word[i:] + word[:i] for i in range(len(word)))


def repeated(word, n):
    return (word * ((n + len(word) - 1) // len(word)))[:n]


def hits(word, forbidden):
    tail = repeated(word, len(word) + max(map(len, forbidden)) - 1)
    return [factor for factor in forbidden if factor in tail]


def automaton(forbidden):
    """Safe proper prefixes, tracking the longest suffix which is a prefix."""
    prefixes = {word[:n] for word in forbidden for n in range(len(word))}
    prefixes = {p for p in prefixes if not any(f in p for f in forbidden)}
    states = sorted(prefixes, key=lambda p: (len(p), p))
    index = {p: i for i, p in enumerate(states)}
    edges = []
    for prefix in states:
        row = {}
        for bit in "01":
            extension = prefix + bit
            if any(extension.endswith(f) for f in forbidden):
                continue
            suffix = next(extension[n:] for n in range(len(extension) + 1)
                          if extension[n:] in index)
            row[bit] = index[suffix]
        edges.append(row)
    return states, edges


def components(edges):
    """Iterative Kosaraju, independent of optional graph packages."""
    reverse = [[] for _ in edges]
    for source, row in enumerate(edges):
        for target in row.values():
            reverse[target].append(source)
    seen, order = set(), []
    for start in range(len(edges)):
        if start in seen:
            continue
        seen.add(start)
        stack = [(start, iter(edges[start].values()))]
        while stack:
            state, following = stack[-1]
            target = next(following, None)
            if target is None:
                order.append(state)
                stack.pop()
            elif target not in seen:
                seen.add(target)
                stack.append((target, iter(edges[target].values())))
    seen, result = set(), []
    for start in reversed(order):
        if start in seen:
            continue
        component, stack = [], [start]
        seen.add(start)
        while stack:
            state = stack.pop()
            component.append(state)
            for target in reverse[state]:
                if target not in seen:
                    seen.add(target)
                    stack.append(target)
        result.append(sorted(component))
    return result


def path_to(start, goal, edges, allowed):
    queue = deque([(start, "")])
    seen = {start}
    while queue:
        state, word = queue.popleft()
        if state == goal:
            return word
        for bit, target in edges[state].items():
            if target in allowed and target not in seen:
                seen.add(target)
                queue.append((target, word + bit))
    raise AssertionError("SCC path missing")


def walk(start, word, edges):
    state, trace = start, [start]
    for bit in word:
        state = edges[state][bit]
        trace.append(state)
    return state, trace


def regress(data, forbidden):
    positives = set(data["positive_tori"])
    frozen = [word for row in data["initial_language_table"]
              for word in row["minimal_forbidden"]]
    results, records = [], []
    for old in data["period_rows"]:
        h = old["h"]
        row = {"h": h, "necklaces": 0, "frozen_killed": 0, "saved_prefix_killed": 0,
               "accepted": 0, "false_positive": 0, "false_negative": 0}
        for bits in itertools.product("01", repeat=h):
            word = "".join(bits)
            if root(word) != word or necklace(word) != word:
                continue
            row["necklaces"] += 1
            obstruction = hits(word, forbidden)
            frozen_obstruction = hits(word, frozen)
            if frozen_obstruction:
                row["frozen_killed"] += 1
            elif obstruction:
                row["saved_prefix_killed"] += 1
            else:
                row["accepted"] += 1
            row["false_positive"] += not obstruction and word not in positives
            row["false_negative"] += bool(obstruction) and word in positives
            records.append({"h": h, "rho": word, "accepted": not obstruction,
                            "obstruction": obstruction[0] if obstruction else None})
        assert row["necklaces"] == old["primitive_necklaces"]
        assert row["frozen_killed"] == old["factor_killed"]
        assert row["saved_prefix_killed"] == old["cone_killed"]
        assert row["accepted"] == old["known_realized"]
        assert row["false_positive"] == row["false_negative"] == 0
        results.append(row)
    return results, records


def main():
    data = json.loads(SOURCE.read_text())
    frozen = [word for row in data["initial_language_table"]
              for word in row["minimal_forbidden"]]
    forbidden = sorted(set(frozen + [c["forbidden_prefix"]
                                    for c in data["candidates"]]), key=lambda w: (len(w), w))
    rows, regression = regress(data, forbidden)
    states, edges = automaton(forbidden)
    sccs = components(edges)
    recurrent, witnesses = [], []
    positives = set(data["positive_tori"])
    for component in sccs:
        allowed = set(component)
        count = sum(t in allowed for s in component for t in edges[s].values())
        if count < len(component):
            continue
        branching = [s for s in component
                     if sum(t in allowed for t in edges[s].values()) > 1]
        recurrent.append({"states": len(component), "edges": count,
                          "branching_states": len(branching), "state_ids": component})
        for start in branching:
            loops = [(bit + path_to(target, start, edges, allowed))
                     for bit, target in edges[start].items() if target in allowed]
            assert len(loops) == 2 and loops[0][0] != loops[1][0]
            for first, second in (loops, loops[::-1]):
                for k in range(1, 5):
                    word = first * k + second
                    primitive = root(word)
                    canonical = necklace(primitive)
                    if canonical in positives:
                        continue
                    assert not hits(canonical, forbidden)
                    assert walk(start, first, edges)[0] == start
                    assert walk(start, second, edges)[0] == start
                    witnesses.append({"start_id": start, "start_suffix": states[start],
                                      "A": first, "B": second, "k": k,
                                      "closed_word": word, "rho": canonical,
                                      "h": len(primitive), "m_period": 2 * len(primitive),
                                      "would_fire_diff420_if_realizable": 420 % (2 * len(primitive)) != 0})
                    break
    witnesses.sort(key=lambda w: (w["h"], w["rho"], len(w["A"]) + len(w["B"])))
    selected = witnesses[0] if witnesses else None
    if selected:
        start = selected["start_id"]
        # A itself can already be exceptional. B is a second return word,
        # so A B^k is a uniformly accepted pumping family for every k >= 0.
        first_root = root(selected["A"])
        if necklace(first_root) not in positives:
            selected.update(k=0, closed_word=selected["A"],
                            rho=necklace(first_root), h=len(first_root),
                            m_period=2 * len(first_root),
                            would_fire_diff420_if_realizable=420 % (2 * len(first_root)) != 0)
        selected["family_formula"] = "A B^k, k >= 0"
        for label in ("A", "B"):
            selected[label + "_state_trace"] = walk(start, selected[label], edges)[1]
        selected["family_checks"] = []
        for k in [0, 1, 2, 3, 4, 5, 10, 100]:
            word = selected["A"] + selected["B"] * k
            assert walk(start, word, edges)[0] == start and not hits(word, forbidden)
            selected["family_checks"].append({"k": k, "length": len(word),
                                               "minimal_period": len(root(word))})
    out = {"source": str(SOURCE.relative_to(HERE.parent)),
           "source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
           "candidate": "Only four primitive periodic words avoid frozen factors and saved prefixes",
           "candidate_killed": bool(witnesses),
           "scope": "Relaxed finite-factor language; no right-realizability conclusion",
           "forbidden_count": len(forbidden), "forbidden_words": forbidden,
           "automaton_states": len(states), "automaton_edges": sum(map(len, edges)),
           "recurrent_components": recurrent, "selected_pumping_witness": selected,
           "regression_totals": {key: sum(row[key] for row in rows) for key in rows[0] if key != "h"},
           "regression_rows": rows, "regression_necklaces": regression,
           "automaton": [{"state": s, "suffix": states[s], "edges": edges[s]} for s in range(len(states))]}
    destination = HERE / "factor-results.json"
    destination.write_text(json.dumps(out, indent=2) + "\n")
    summary = {key: out[key] for key in out if key not in
               ("regression_necklaces", "automaton", "forbidden_words")}
    summary["recurrent_components"] = [{key: value for key, value in component.items()
                                        if key != "state_ids"} for component in recurrent]
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
