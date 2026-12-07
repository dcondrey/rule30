"""Exact regular languages of finite quiet, uncaptured seeds under drive 0011."""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
from functools import cache
import hashlib
import json
from pathlib import Path

from supports import nonnegative


HERE = Path(__file__).resolve().parent
CAP_PATH = HERE.parent / "safe-invariant-multi/caps.json"


def macro(row: int, drive: tuple[int, ...] = (0, 0, 1, 1)) -> int:
    for wall in drive:
        row = ((row << 1) | wall) ^ (row | (row >> 1))
    return row


@dataclass(frozen=True)
class DFA:
    transitions: tuple[tuple[int, int], ...]
    accepting: frozenset[int]
    start: int = 0

    def accepts(self, word: tuple[int, ...]) -> bool:
        state = self.start
        for bit in word:
            state = self.transitions[state][bit]
        return state in self.accepting

    def shortest(self) -> tuple[int, ...] | None:
        parents: dict[int, tuple[int, int] | None] = {self.start: None}
        pending = deque((self.start,))
        while pending:
            state = pending.popleft()
            if state in self.accepting:
                result = []
                while parents[state] is not None:
                    previous, bit = parents[state]
                    result.append(bit)
                    state = previous
                return tuple(reversed(result))
            for bit, successor in enumerate(self.transitions[state]):
                if successor not in parents:
                    parents[successor] = state, bit
                    pending.append(successor)
        return None


def word(seed: int) -> tuple[int, ...]:
    return tuple((seed >> i) & 1 for i in range(seed.bit_length()))


def zero_tail(dfa: DFA) -> DFA:
    accepting = set(dfa.accepting)
    reverse = [[] for _ in dfa.transitions]
    for state, successors in enumerate(dfa.transitions):
        reverse[successors[0]].append(state)
    pending = deque(accepting)
    while pending:
        state = pending.popleft()
        for previous in reverse[state]:
            if previous not in accepting:
                accepting.add(previous)
                pending.append(previous)
    return DFA(dfa.transitions, frozenset(accepting), dfa.start)


def cap_language(*, finite_zero_suffix: bool = True) -> DFA:
    if type(finite_zero_suffix) is not bool:
        raise ValueError("finite_zero_suffix must be Boolean")
    caps = json.loads(CAP_PATH.read_text())
    cap = next(c for c in caps if c["name"] == "X")
    assert cap["window"] == 14 and len(cap["states"]) == 15
    transitions: list[list[set[int]]] = [[set(), set()], [set((1,)), set((1,))]]

    def literal(bits: tuple[int, ...], target: int) -> None:
        state = 0
        for i, bit in enumerate(bits):
            successor = target if i == len(bits) - 1 else len(transitions)
            if successor == len(transitions):
                transitions.append([set(), set()])
            transitions[state][bit].add(successor)
            state = successor

    literal((0, 1, 0, 0, 0, 0, 0), 0)
    for encoded in cap["states"]:
        literal(tuple((encoded >> i) & 1 for i in range(14)), 1)
    states = [frozenset((0,))]
    index = {states[0]: 0}
    edges = []
    for state in states:
        successors = []
        for bit in (0, 1):
            nxt = frozenset((1,)) if 1 in state else frozenset(
                target for source in state for target in transitions[source][bit]
            )
            if nxt not in index:
                index[nxt] = len(states)
                states.append(nxt)
            successors.append(index[nxt])
        edges.append(tuple(successors))
    result = DFA(tuple(edges), frozenset(i for i, state in enumerate(states) if 1 in state))
    return zero_tail(result) if finite_zero_suffix else result


def initial_survivors(capture: DFA) -> DFA:
    states = [(0, capture.start)]
    index = {states[0]: 0}
    edges = []
    for phase, cap in states:
        successors = []
        for bit in (0, 1):
            next_phase = (1 if bit == 0 else 3) if phase == 0 else (
                (2 if bit == 1 else 3) if phase == 1 else phase
            )
            nxt = next_phase, capture.transitions[cap][bit]
            if nxt not in index:
                index[nxt] = len(states)
                states.append(nxt)
            successors.append(index[nxt])
        edges.append(tuple(successors))
    return DFA(tuple(edges), frozenset(i for i, (phase, cap) in enumerate(states)
                                       if phase == 2 and cap not in capture.accepting))


def minimize(dfa: DFA) -> tuple[DFA, tuple[int, ...]]:
    size = len(dfa.transitions)
    blocks = [set(dfa.accepting), set(range(size)) - set(dfa.accepting)]
    blocks = [block for block in blocks if block]
    labels = [0] * size
    for label, block in enumerate(blocks):
        for state in block:
            labels[state] = label
    reverse = [[[] for _ in range(size)] for _ in (0, 1)]
    for state, successors in enumerate(dfa.transitions):
        for bit, successor in enumerate(successors):
            reverse[bit][successor].append(state)
    first = min(range(len(blocks)), key=lambda i: len(blocks[i]))
    queue = deque((first,))
    pending = {first}
    while queue:
        splitter = queue.popleft()
        pending.remove(splitter)
        original = tuple(blocks[splitter])
        for bit in (0, 1):
            groups: dict[int, set[int]] = {}
            for target in original:
                for previous in reverse[bit][target]:
                    groups.setdefault(labels[previous], set()).add(previous)
            for label, inside in groups.items():
                if len(inside) == len(blocks[label]):
                    continue
                outside = blocks[label] - inside
                blocks[label] = outside
                new = len(blocks)
                blocks.append(inside)
                for state in inside:
                    labels[state] = new
                if label in pending:
                    pending.add(new)
                    queue.append(new)
                else:
                    chosen = new if len(inside) < len(outside) else label
                    if chosen not in pending:
                        pending.add(chosen)
                        queue.append(chosen)
    reachable = [labels[dfa.start]]
    numbering = {reachable[0]: 0}
    edges = []
    for label in reachable:
        representative = min(blocks[label])
        successors = []
        for target in dfa.transitions[representative]:
            nxt = labels[target]
            if nxt not in numbering:
                numbering[nxt] = len(reachable)
                reachable.append(nxt)
            successors.append(numbering[nxt])
        edges.append(tuple(successors))
    reduced = DFA(tuple(edges), frozenset(numbering[label] for label in reachable
                                          if min(blocks[label]) in dfa.accepting))
    quotient = tuple(numbering[labels[state]] for state in range(size))
    assert quotient[dfa.start] == reduced.start
    for state, successors in enumerate(dfa.transitions):
        assert (state in dfa.accepting) == (quotient[state] in reduced.accepting)
        assert tuple(quotient[target] for target in successors) == reduced.transitions[quotient[state]]
    return reduced, quotient


def scan(state: tuple[int, int, int], bit: int, target: DFA) -> tuple[int, int, int]:
    count, history, output_state = state
    if count < 8:
        history |= bit << count
        count += 1
        emitted = None if count < 5 else (macro(history) >> (count - 5)) & 1
    else:
        window = history | (bit << 8)
        history = window >> 1
        emitted = (macro(window) >> 4) & 1
    if emitted is not None:
        output_state = target.transitions[output_state][emitted]
    return count, history, output_state


def flush(state: tuple[int, int, int], target: DFA) -> int:
    for _ in range(8):
        state = scan(state, 0, target)
    return state[2]


@dataclass(frozen=True)
class Scanner:
    transitions: tuple[tuple[tuple[int, int], tuple[int, int]], ...]
    endings: tuple[tuple[int, ...], ...]

    def finish(self, state: int, output: int, target: DFA) -> int:
        for bit in self.endings[state]:
            output = target.transitions[output][bit]
        return output


@cache
def scanner() -> Scanner:
    states = [(count, history) for count in range(9) for history in range(1 << count)]
    index = {state: i for i, state in enumerate(states)}
    edges = []
    for count, history in states:
        successors = []
        for bit in (0, 1):
            if count < 8:
                next_history = history | (bit << count)
                next_count = count + 1
                emitted = -1 if next_count < 5 else (macro(next_history) >> (next_count - 5)) & 1
            else:
                window = history | (bit << 8)
                next_history, next_count = window >> 1, 8
                emitted = (macro(window) >> 4) & 1
            successors.append((index[next_count, next_history], emitted))
        edges.append(tuple(successors))
    labels = [0] * len(states)
    while True:
        classes = {}
        refined = []
        for successors in edges:
            signature = tuple((emitted, labels[target]) for target, emitted in successors)
            refined.append(classes.setdefault(signature, len(classes)))
        if refined == labels:
            break
        labels = refined
    representatives = {}
    for i, label in enumerate(labels):
        representatives.setdefault(label, i)
    reachable = [labels[0]]
    numbering = {reachable[0]: 0}
    reduced = []
    for label in reachable:
        successors = []
        for target, emitted in edges[representatives[label]]:
            nxt = labels[target]
            if nxt not in numbering:
                numbering[nxt] = len(reachable)
                reachable.append(nxt)
            successors.append((numbering[nxt], emitted))
        reduced.append(tuple(successors))
    for i, successors in enumerate(edges):
        assert tuple((numbering[labels[target]], emitted) for target, emitted in successors) == reduced[numbering[labels[i]]]
    endings = []
    for state in range(len(reduced)):
        emitted_bits = []
        for _ in range(8):
            state, emitted = reduced[state][0]
            if emitted >= 0:
                emitted_bits.append(emitted)
        endings.append(tuple(emitted_bits))
    return Scanner(tuple(reduced), tuple(endings))


def live_states(dfa: DFA) -> frozenset[int]:
    reverse = [[] for _ in dfa.transitions]
    for state, successors in enumerate(dfa.transitions):
        for target in successors:
            reverse[target].append(state)
    live = set(dfa.accepting)
    pending = deque(live)
    while pending:
        for previous in reverse[pending.popleft()]:
            if previous not in live:
                live.add(previous)
                pending.append(previous)
    return frozenset(live)


class StateBudget(RuntimeError):
    pass


def predecessor(domain: DFA, target: DFA, state_limit: int) -> tuple[DFA, int]:
    nonnegative(state_limit, "state_limit")
    if state_limit < 1:
        raise ValueError("state_limit must be positive")
    live = live_states(domain)
    target_live = live_states(target)
    transducer = scanner()
    initial = domain.start, 0, target.start
    states: list[tuple[int, int, int] | None] = [initial]
    index = {initial: 0}
    edges = []
    accepting = set()
    for i, state in enumerate(states):
        if state is None:
            edges.append((i, i))
            continue
        dom, scanned, output = state
        if dom in domain.accepting and transducer.finish(scanned, output, target) in target.accepting:
            accepting.add(i)
        successors = []
        for bit in (0, 1):
            next_dom = domain.transitions[dom][bit]
            next_scanned, emitted = transducer.transitions[scanned][bit]
            next_output = output if emitted < 0 else target.transitions[output][emitted]
            nxt = None if next_dom not in live or next_output not in target_live else (next_dom, next_scanned, next_output)
            if nxt not in index:
                if len(states) == state_limit:
                    raise StateBudget(f"predecessor exceeded {state_limit} states")
                index[nxt] = len(states)
                states.append(nxt)
            successors.append(index[nxt])
        edges.append(tuple(successors))
    reduced, _ = minimize(DFA(tuple(edges), frozenset(accepting)))
    return reduced, len(states)


def direct_survivor(seed: int, blocks: int, capture: DFA) -> bool:
    if seed & 3 != 2:
        return False
    row = seed
    for k in range(blocks + 1):
        if row & 1 or capture.accepts(word(row)):
            return False
        if k != blocks:
            row = macro(row)
    return True


def encode(dfa: DFA) -> dict:
    return {"transitions": dfa.transitions, "accepting": sorted(dfa.accepting), "start": dfa.start}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-h", type=int, default=4)
    parser.add_argument("--state-limit", type=int, default=200000)
    args = parser.parse_args()
    nonnegative(args.max_h, "max_h")
    capture, _ = minimize(cap_language())
    domain, _ = minimize(initial_survivors(capture))
    current = domain
    rows = []
    stopped = None
    for h in range(args.max_h + 1):
        raw_states = len(current.transitions)
        if h:
            previous = current
            try:
                current, raw_states = predecessor(domain, previous, args.state_limit)
            except StateBudget as exc:
                stopped = {"h": h, "reason": str(exc)}
                break
        shortest = current.shortest()
        seed = None if shortest is None else sum(bit << i for i, bit in enumerate(shortest))
        if seed is not None:
            assert shortest[-1] == 1 and seed.bit_length() == len(shortest)
            assert direct_survivor(seed, h, capture)
        for candidate in range(1 << 10):
            assert current.accepts(word(candidate)) == direct_survivor(candidate, h, capture)
        artifact = json.dumps(encode(current), separators=(",", ":")) + "\n"
        name = f"survivor-dfa-h{h:02d}.json"
        (HERE / name).write_text(artifact)
        row = {"h": h, "raw_states": raw_states, "minimal_states": len(current.transitions),
               "minimum_seed_width": None if shortest is None else len(shortest),
               "witness_seed": seed, "dfa": name,
               "dfa_sha256": hashlib.sha256(artifact.encode()).hexdigest()}
        rows.append(row)
        print(json.dumps(row), flush=True)
        if shortest is None:
            break
    report = {"status": "passed", "scope": "Each completed horizon is exact over all finite seed widths; no unbounded-h divergence theorem.",
              "capture_dfa_states": len(capture.transitions), "horizons": rows, "stopped": stopped,
              "scanner_states": len(scanner().transitions),
              "sha256": {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest()
                         for name in ("RESULTS.md", "survivors.py", "test_quiet.py")},
              "cap_sha256": hashlib.sha256(CAP_PATH.read_bytes()).hexdigest()}
    (HERE / "survivor-verification.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
