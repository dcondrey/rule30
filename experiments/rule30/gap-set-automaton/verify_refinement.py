"""Verify every product edge using direct substring/suffix matching."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
from refine import Avoid

HERE = Path(__file__).resolve().parent


def main():
    width = 24
    report = json.loads((HERE / f"refined-w{width}.json").read_text())
    graph = HERE / f"refined-graph-w{width}.npz"
    archive = np.load(graph)
    states, edges = archive["states"], archive["edges"]
    base = np.load(HERE / f"graph-w{width}.npz")["edges"]
    machine = Avoid(report["minimal_forbidden_words"])
    prefixes = {0: ""}
    stack = [0]
    while stack:
        state = stack.pop()
        for bit, child in machine.next[state].items():
            assert child not in prefixes
            prefixes[child] = prefixes[state] + bit
            stack.append(child)
    inverse = {word: state for state, word in prefixes.items()}
    cache = {}

    def naive(state, word):
        key = state, word
        if key not in cache:
            text = prefixes[state] + word
            if any(bad in text for bad in machine.words):
                value = -1
            else:
                value = next(
                    inverse[text[k:]]
                    for k in range(len(text) + 1)
                    if text[k:] in inverse
                )
            cache[key] = value
        return cache[key]

    checked = 0
    for index, (strip, ac) in enumerate(states):
        for g, target in enumerate(edges[index], 1):
            a = naive(int(ac), "0" * g + "1")
            b = int(base[strip, g - 1])
            if a < 0 or b < 0:
                assert target == -1
            else:
                assert target >= 0 and tuple(states[target]) == (b, a)
            checked += 1
    reachable = {0}
    stack = [0]
    while stack:
        q = stack.pop()
        for t in edges[q]:
            if t >= 0 and int(t) not in reachable:
                reachable.add(int(t))
                stack.append(int(t))
    assert len(reachable) == len(states)
    out = {
        "width": width,
        "checked_product_edges": checked,
        "all_states_reachable": True,
        "distinct_naive_matcher_transitions": len(cache),
        "graph_sha256": hashlib.sha256(graph.read_bytes()).hexdigest(),
        "refinement_report_sha256": hashlib.sha256(
            (HERE / f"refined-w{width}.json").read_bytes()
        ).hexdigest(),
    }
    (HERE / f"refinement-verification-w{width}.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
