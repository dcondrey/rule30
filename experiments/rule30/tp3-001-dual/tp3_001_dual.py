#!/usr/bin/env python3
"""Zero-tail macro dual for the period-three centre word 001.

The macro is derived from the inverse carry generators and the 001 pin
schedule (phases 0 and 1 free, phase 2 pinned to parity one), cross-checked
against the forward finite-signature dynamics, and then subjected to the
same two-consecutive-zero-digit tight-edge longest-path closure used for 011.
Factors are chosen greedily; the order found is recorded in the artifact.

Writes ``dual-certificate.json`` in this directory.
"""

from __future__ import annotations

import hashlib
import json
import sys
from collections import deque
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from period3_011_zero_tail_dual import ROOT_XOR, SECTION, word_action  # noqa: E402

TRIGRAMS = tuple(product(range(3), repeat=3))
BOUNDARY = 3


def inverse_generator_bits(symbol: int, bits: list[int]) -> tuple[list[int], int]:
    out = []
    for bit in bits:
        out.append(bit ^ ROOT_XOR[symbol])
        symbol = SECTION[symbol][bit]
    return out, symbol


def derive_macro(period: tuple[int, int, int]):
    """Return [(branch_bits, block_value, section_word)] for a phase-0 macro.

    Forward: S_(p+1) = g_(b_p)(S_p >> 1) with b_p = 2 if parity else centre;
    a centre-one phase pins parity to 1 xor next centre.  Inverting the
    three steps writes S_0 = block + 8 * section_word(S_3).
    """
    free = [p for p in range(3) if period[p] == 0]
    result = []
    for choice in product((0, 1), repeat=len(free)):
        picks = iter(choice)
        parity, generator = {}, {}
        for p in range(3):
            centre, following = period[p], period[(p + 1) % 3]
            parity[p] = next(picks) if centre == 0 else 1 ^ following
            generator[p] = 2 if parity[p] else centre
        known: list[int] = []
        word: list[int] = []
        for p in (2, 1, 0):
            shifted, state = inverse_generator_bits(generator[p], known)
            known = [parity[p]] + shifted
            word.append(state)
        block = sum(bit << i for i, bit in enumerate(known))
        result.append((choice, block, tuple(word)))
    return result


MACRO_011 = derive_macro((0, 1, 1))
MACRO_001 = derive_macro((0, 0, 1))
assert [(b, s) for _, b, s in MACRO_011] == [(0, (2, 0, 0)), (7, (2, 0, 2))]
BLOCK = tuple(b for _, b, _ in MACRO_001)
PREFIX = tuple(s for _, _, s in MACRO_001)
BRANCHES = tuple(c for c, _, _ in MACRO_001)


def zero_transition(word, block=BLOCK, prefix=PREFIX):
    choices = []
    for branch, value in enumerate(block):
        output, section = word_action(word, value)
        if output == 0:
            choices.append((branch, prefix[branch] + section))
    if len(choices) > 1:
        raise AssertionError("two branches emit zero")
    return choices[0] if choices else None


def forward_crosscheck(max_length: int = 8) -> dict:
    """Check block/section against the repository's forward signature map."""
    from period3_signature import signature, signature_driven_step

    period = (0, 0, 1)
    survivors = 0
    seen = set()
    for length in range(max_length + 1):
        for core in product(range(3), repeat=length):
            s0 = signature(core)
            if s0 in seen:
                continue
            seen.add(s0)
            s1 = signature_driven_step(s0, period, 0)
            if s1 is None:
                continue
            s2 = signature_driven_step(s1, period, 1)
            if s2 is None:
                continue
            s3 = signature_driven_step(s2, period, 2)
            if s3 is None:
                continue
            branch = BRANCHES.index((s0 & 1, s1 & 1))
            assert s0 & 7 == BLOCK[branch], (core, s0)
            bits = s0.bit_length() + s3.bit_length() + 8
            image, _ = word_action(PREFIX[branch], s3, bits)
            assert image == (s0 >> 3) % (1 << bits), (core, s0, s3)
            survivors += 1
    return {"max_length": max_length, "distinct_signatures": len(seen), "three_step_survivors": survivors}


# ---------------------------------------------------------------- graphs

def build_graph(first: int, second: int, block=BLOCK, prefix=PREFIX):
    """Two consecutive zero digits: input u, output D(u) = P_first + sec(u)."""
    second_start, _ = word_action(prefix[first], block[second])
    initial = (block[first], second_start, BOUNDARY, BOUNDARY, prefix[first][-2], prefix[first][-1])
    states = {initial}
    queue = deque([initial])
    edges = {}
    while queue:
        state = queue.popleft()
        q1, q2, i1, i2, o1, o2 = state
        outgoing = []
        for symbol in range(3):
            (n1, emitted) = _gen(symbol, q1)
            (n2, _) = _gen(emitted, q2)
            nxt = (n1, n2, i2, symbol, o2, emitted)
            outgoing.append((nxt, (i1, i2, symbol), (o1, o2, emitted)))
            if nxt not in states:
                states.add(nxt)
                queue.append(nxt)
        edges[state] = outgoing
    terminals = {s for s in states if s[0] == 0 and s[1] == 0}
    return {"initial": initial, "states": states, "edges": edges, "terminals": terminals,
            "prefix_trigram": prefix[first], "pair": (first, second)}


def _gen(symbol: int, value: int) -> tuple[int, int]:
    output, section = word_action((symbol,), value)
    return output, section[0]


def weight(factor, input_triple, output_triple) -> int:
    return int(output_triple == factor) - int(input_triple == factor)


class PositiveCycle(Exception):
    pass


def longest(graph, factor):
    """All-path longest distances from the initial state (Bellman-Ford)."""
    dist = {s: None for s in graph["states"]}
    dist[graph["initial"]] = int(graph["prefix_trigram"] == factor)
    for _ in range(len(graph["states"]) + 1):
        changed = False
        for source, outgoing in graph["edges"].items():
            if dist[source] is None:
                continue
            for target, it, ot in outgoing:
                if target not in dist:
                    continue
                cand = dist[source] + weight(factor, it, ot)
                if dist[target] is None or cand > dist[target]:
                    dist[target] = cand
                    changed = True
        if not changed:
            return {s: v for s, v in dist.items() if v is not None}
    raise PositiveCycle(factor)


def restrict(graph, factor):
    """Return (max over terminals, equality-restricted graph or None)."""
    dist = longest(graph, factor)
    terms = [s for s in graph["terminals"] if s in dist]
    if not terms:
        return None, None
    maximum = max(dist[s] for s in terms)
    if maximum > 0:
        return maximum, None
    tight = {s: [] for s in graph["states"]}
    reverse = {s: [] for s in graph["states"]}
    for source, outgoing in graph["edges"].items():
        if source not in dist:
            continue
        for edge in outgoing:
            target, it, ot = edge
            if target in dist and dist[target] == dist[source] + weight(factor, it, ot):
                tight[source].append(edge)
                reverse[target].append(source)
    terminals = {s for s in terms if dist[s] == 0}
    useful = set(terminals)
    queue = deque(useful)
    while queue:
        t = queue.popleft()
        for s in reverse[t]:
            if s not in useful:
                useful.add(s)
                queue.append(s)
    if graph["initial"] not in useful:
        restricted = dict(graph, states=set(), edges={}, terminals=set())
    else:
        restricted = dict(graph, states=useful,
                          edges={s: [e for e in tight[s] if e[0] in useful] for s in useful},
                          terminals=terminals)
    return maximum, restricted


def size(graphs):
    """States plus useful edges; a tight restriction can prune edges only."""
    return sum(len(g["states"]) + sum(len(v) for v in g["edges"].values()) for g in graphs)


def greedy(graphs, order=None):
    chosen, report = [], []
    remaining = list(TRIGRAMS)
    while True:
        best = None
        candidates = [order[len(chosen)]] if order is not None and len(chosen) < len(order) else remaining
        if order is not None and len(chosen) >= len(order):
            break
        for factor in candidates:
            maxima, following, ok = [], [], True
            for g in graphs:
                if not g["states"]:
                    following.append(g)
                    continue
                try:
                    m, r = restrict(g, factor)
                except PositiveCycle:
                    ok = False
                    break
                if m is None:
                    following.append(dict(g, states=set(), edges={}, terminals=set()))
                    continue
                if m > 0:
                    ok = False
                    break
                maxima.append(m)
                following.append(r)
            if not ok:
                continue
            gain = size(graphs) - size(following)
            key = (gain, tuple(-x for x in factor))
            if best is None or key > best[0]:
                best = (key, factor, following, max(maxima) if maxima else None)
        if best is None or (order is None and best[0][0] <= 0):
            break
        _, factor, graphs, maximum = best
        chosen.append(factor)
        remaining.remove(factor)
        report.append({"factor": "".join(map(str, factor)), "max": maximum,
                       "states_after": size(graphs)})
    return chosen, report, graphs


def consumed_trigrams(graphs):
    """Input trigrams on useful edges of the final equality graphs."""
    seen = set()
    for g in graphs:
        for source, outgoing in g["edges"].items():
            for _t, it, _ot in outgoing:
                if BOUNDARY not in it:
                    seen.add(it)
    return seen


def first_factor_failure_witness(graphs, factor):
    """Shortest input word on a positive path for a rejected factor."""
    for g in graphs:
        start = g["initial"]
        base = int(g["prefix_trigram"] == factor)
        best = {(start, base): ()}
        queue = deque([(start, base)])
        while queue:
            node = queue.popleft()
            state, value = node
            word = best[node]
            if state in g["terminals"] and value > 0:
                return {"pair": g["pair"], "word": "".join(map(str, word)), "gain": value}
            if len(word) >= 14:
                continue
            for target, it, ot in g["edges"][state]:
                nxt = (target, max(-6, min(6, value + weight(factor, it, ot))))
                if nxt not in best:
                    best[nxt] = word + (it[2],)
                    queue.append(nxt)
    return None


def control_011() -> list[int]:
    """Reproduce the published 011 equality graphs (452 useful states each)."""
    from period3_011_zero_tail_dual import BRANCH_BLOCK, BRANCH_SECTION, LEX_FACTORS

    graphs = [build_graph(a, b, BRANCH_BLOCK, BRANCH_SECTION) for a in range(2) for b in range(2)]
    _, report, final = greedy(graphs, order=list(LEX_FACTORS))
    assert len(report) == len(LEX_FACTORS) and all(r["max"] is None or r["max"] <= 0 for r in report)
    return [len(g["states"]) for g in final]


def main() -> None:
    control = control_011()
    assert control == [452, 452, 452, 452], control
    blocks_distinct = len(set(BLOCK)) == len(BLOCK)
    cross = forward_crosscheck(8)
    graphs = [build_graph(a, b) for a in range(4) for b in range(4)]
    initial_sizes = [len(g["states"]) for g in graphs]
    chosen, report, final = greedy(graphs)
    rejected = {}
    for factor in TRIGRAMS:
        if factor in chosen:
            continue
        w = first_factor_failure_witness(final, factor)
        rejected["".join(map(str, factor))] = w
    consumed = consumed_trigrams(final)
    chosen_consumed = sorted("".join(map(str, f)) for f in consumed if f in chosen)
    cert = {
        "control_011_equality_states": control,
        "period": [0, 0, 1],
        "branches": [{"parities": list(c), "block_lowfirst_value": b, "prefix": "".join(map(str, s))}
                     for c, b, s in MACRO_001],
        "blocks_distinct": blocks_distinct,
        "forward_crosscheck": cross,
        "graph_initial_states": initial_sizes,
        "lex_order": report,
        "final_equality_states": [len(g["states"]) for g in final],
        "final_consumed_trigrams": sorted("".join(map(str, f)) for f in consumed),
        "chosen_factors_consumed_on_equality": chosen_consumed,
        "unchosen_factor_witnesses_on_equality": rejected,
    }
    out = HERE / "dual-certificate.json"
    out.write_text(json.dumps(cert, indent=1) + "\n")
    print(json.dumps({k: cert[k] for k in ("branches", "blocks_distinct", "forward_crosscheck",
                                           "lex_order", "final_equality_states",
                                           "final_consumed_trigrams",
                                           "chosen_factors_consumed_on_equality")}, indent=1))
    print("sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
