"""Exact power-node transduction for the three-state itinerary map K.

Repeated INPUT blocks can be processed without expanding their exponent.
This does not skip an arbitrary number of K ITERATES.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path
import time


PERMS = ((0, 3, 2, 1), (1, 2, 3, 0), (3, 2, 1, 0))
STATE_MAPS = ((0, 1, 2), (2, 2, 2), (2, 2, 1), (1, 0, 0))
MONOID = ((0, 1, 2), (2, 2, 1), (1, 1, 2), (1, 0, 0),
          (0, 1, 1), (0, 0, 0), (1, 1, 1), (2, 2, 2))


def step(state, digit):
    out = PERMS[state][digit]
    return out, (0 if out == 0 else 1 if out == 1 else 2)


def oracle_step(state, digit):
    # Independent arithmetic formula for the three output permutations.
    out = ((-digit) if state == 0 else (digit + 1) if state == 1 else (3 - digit)) % 4
    return out, (0 if out == 0 else 1 if out == 1 else 2)


def compose(first, second):
    return tuple(second[first[s]] for s in range(3))


def state_orbit(mapping, start):
    states, seen = [], {}
    while start not in seen:
        seen[start] = len(states)
        states.append(start)
        start = mapping[start]
    mu = seen[start]
    return states, mu, len(states) - mu


def orbit_at(states, mu, period, n):
    return states[n] if n < len(states) else states[mu + (n - mu) % period]


def map_power(mapping, n):
    return tuple(orbit_at(*state_orbit(mapping, s), n) for s in range(3))


def literal(word, state):
    out = []
    for digit in word:
        digit, state = oracle_step(state, digit)
        out.append(digit)
    return out, state


class RepeatSLP:
    """Chronological input grammar with exact full-state boundary metadata."""
    def __init__(self):
        self.nodes, self.intern, self.cache = [], {}, {}
        self.requests = self.misses = self.intern_requests = 0
        self.empty = self.make(("empty",), 0, MONOID[0])
        self.leaves = [self.make(("digit", d), 1, STATE_MAPS[d]) for d in range(4)]

    def make(self, key, length, mapping):
        self.intern_requests += 1
        if key not in self.intern:
            assert mapping in MONOID
            self.intern[key] = len(self.nodes)
            self.nodes.append({"key": key, "length": length, "mapping": mapping})
        return self.intern[key]

    def concat(self, left, right):
        if left == self.empty:
            return right
        if right == self.empty:
            return left
        a, b = self.nodes[left], self.nodes[right]
        return self.make(("concat", left, right), a["length"] + b["length"],
                         compose(a["mapping"], b["mapping"]))

    def repeat(self, node, count):
        assert count >= 0
        if not count or node == self.empty:
            return self.empty
        if count == 1:
            return node
        info = self.nodes[node]
        if info["key"][0] == "repeat":
            _, child, old_count = info["key"]
            return self.repeat(child, old_count * count)
        return self.make(("repeat", node, count), info["length"] * count,
                         map_power(info["mapping"], count))

    def word(self, digits):
        nodes = [self.leaves[d] for d in digits]
        if not nodes:
            return self.empty
        while len(nodes) > 1:
            nodes = [self.concat(nodes[i], nodes[i + 1]) if i + 1 < len(nodes) else nodes[i]
                     for i in range(0, len(nodes), 2)]
        return nodes[0]

    def transduce(self, node, state):
        self.requests += 1
        key = node, state
        if key in self.cache:
            return self.cache[key]
        self.misses += 1
        info = self.nodes[node]
        kind, *args = info["key"]
        if kind == "empty":
            answer = self.empty, state
        elif kind == "digit":
            out, following = step(state, args[0])
            answer = self.leaves[out], following
        elif kind == "concat":
            left, middle = self.transduce(args[0], state)
            right, following = self.transduce(args[1], middle)
            answer = self.concat(left, right), following
        else:
            assert kind == "repeat"
            child, count = args
            states, mu, period = state_orbit(self.nodes[child]["mapping"], state)
            assert mu <= 1 and period <= 2
            prefix_count = min(count, mu)
            out = self.empty
            for index in range(prefix_count):
                piece, _ = self.transduce(child, states[index])
                out = self.concat(out, piece)
            remaining = count - prefix_count
            if remaining:
                cycles, remainder = divmod(remaining, period)
                pieces = []
                for index in range(period):
                    piece, _ = self.transduce(child, states[mu + index])
                    pieces.append(piece)
                if cycles:
                    block = pieces[0] if period == 1 else self.concat(*pieces)
                    out = self.concat(out, self.repeat(block, cycles))
                for piece in pieces[:remainder]:
                    out = self.concat(out, piece)
            answer = out, orbit_at(states, mu, period, count)
        assert self.nodes[answer[0]]["length"] == info["length"]
        assert answer[1] == info["mapping"][state]
        self.cache[key] = answer
        return answer

    def digit_at(self, node, index):
        assert 0 <= index < self.nodes[node]["length"]
        while True:
            kind, *args = self.nodes[node]["key"]
            if kind == "digit":
                return args[0]
            if kind == "concat":
                length = self.nodes[args[0]]["length"]
                if index < length:
                    node = args[0]
                else:
                    node, index = args[1], index - length
            else:
                assert kind == "repeat"
                node = args[0]
                index %= self.nodes[node]["length"]

    def flatten(self, node):
        assert self.nodes[node]["length"] <= 1000
        return [self.digit_at(node, i) for i in range(self.nodes[node]["length"])]


def streaming_orbit(input_period, starting_states):
    key = 0, tuple(starting_states)
    seen, rows = {}, []
    while key not in seen:
        seen[key] = len(rows)
        phase, states = key
        digit = input_period[phase]
        following = []
        for state in states:
            digit, state = step(state, digit)
            following.append(state)
        nxt = (phase + 1) % len(input_period), tuple(following)
        rows.append({"phase": phase, "states": list(states), "output": digit,
                     "next_phase": nxt[0], "next_states": list(nxt[1])})
        key = nxt
        assert len(rows) <= len(input_period) * 3 ** len(starting_states)
    mu = seen[key]
    return {"input_period": list(input_period), "starting_states": list(starting_states),
            "rows": rows, "transient": mu, "state_period": len(rows) - mu,
            "output_prefix": [row["output"] for row in rows[:mu]],
            "output_cycle": [row["output"] for row in rows[mu:]]}


def verify_streaming_orbit(cert):
    rows = cert["rows"]
    phase, states = 0, cert["starting_states"]
    seen = set()
    for row in rows:
        assert row["phase"] == phase and row["states"] == states
        assert (phase, tuple(states)) not in seen
        seen.add((phase, tuple(states)))
        digit = cert["input_period"][phase]
        following = []
        for state in states:
            digit, state = oracle_step(state, digit)
            following.append(state)
        phase = (phase + 1) % len(cert["input_period"])
        states = following
        assert row["output"] == digit
        assert row["next_phase"] == phase and row["next_states"] == states
    assert (phase, states) == (rows[cert["transient"]]["phase"],
                                rows[cert["transient"]]["states"])
    assert cert["state_period"] == len(rows) - cert["transient"]
    assert cert["output_prefix"] == [row["output"] for row in rows[:cert["transient"]]]
    assert cert["output_cycle"] == [row["output"] for row in rows[cert["transient"]:]]


def verify():
    started = time.monotonic()
    local = []
    for state, digit in itertools.product(range(3), range(4)):
        out, nxt = step(state, digit)
        assert (out, nxt) == oracle_step(state, digit)
        assert nxt == STATE_MAPS[digit][state]
        local.append([state, digit, out, nxt])
    multiplication = []
    for a in MONOID:
        row = []
        for b in MONOID:
            row.append(MONOID.index(compose(a, b)))
        multiplication.append(row)
    state_orbits = []
    for index, mapping in enumerate(MONOID):
        for start in range(3):
            orbit, mu, period = state_orbit(mapping, start)
            assert mu <= 1 and period <= 2
            state_orbits.append({"map_index": index, "start": start, "orbit": orbit,
                                 "transient": mu, "period": period})
    literal_controls = 0
    for block in ("0", "1", "2", "3", "02", "3113", "203"):
        digits = list(map(int, block))
        for count in (0, 1, 2, 3, 17):
            arena = RepeatSLP()
            node = arena.repeat(arena.word(digits), count)
            for start in range(3):
                output, following = arena.transduce(node, start)
                want, state = literal(digits * count, start)
                assert arena.flatten(output) == want and following == state
                literal_controls += 1

    # A large input exponent is encoded and processed; its word is never expanded.
    arena = RepeatSLP()
    count = 10 ** 30 + 1
    block = [2, 0, 3]
    node = arena.repeat(arena.word(block), count)
    input_nodes = len(arena.nodes)
    output, following = arena.transduce(node, 2)
    positions = (0, 1, 2, 3, 4, 10 ** 29, 3 * count - 3, 3 * count - 2, 3 * count - 1)
    probes = []
    # Independent binary powering of the three-state block map.
    base_map = tuple(literal(block, state)[1] for state in range(3))
    def independent_power(start, exponent):
        mapping = base_map
        while exponent:
            if exponent & 1:
                start = mapping[start]
            mapping = tuple(mapping[mapping[s]] for s in range(3))
            exponent >>= 1
        return start
    for position in positions:
        quotient, remainder = divmod(position, 3)
        state = independent_power(2, quotient)
        want = literal(block, state)[0][remainder]
        assert arena.digit_at(output, position) == want
        probes.append({"position": str(position), "digit": want})
    assert following == independent_power(2, count)
    huge = {"block": "203", "count": str(count), "expanded_length": str(3 * count),
            "input_grammar_nodes": input_nodes, "total_constructed_nodes": len(arena.nodes),
            "new_nodes": len(arena.nodes) - input_nodes, "transduction_requests": arena.requests,
            "distinct_node_state_transductions": arena.misses,
            "intern_requests_including_input": arena.intern_requests,
            "final_state": following, "digit_probes": probes}

    constant_controls = []
    for digit in range(4):
        for starts in itertools.product(range(3), repeat=2):
            cert = streaming_orbit([digit], starts)
            verify_streaming_orbit(cert)
            assert cert["transient"] <= 2 and cert["state_period"] <= 2
            constant_controls.append(cert)
    fourth = streaming_orbit([0], [2] * 4)
    verify_streaming_orbit(fourth)
    assert all(row["output"] == 2 * (t % 2) for t, row in enumerate(fourth["rows"]))
    assert fourth["state_period"] % 2 == 0
    sixth = streaming_orbit([0, 2], [2, 2])
    verify_streaming_orbit(sixth)
    assert sixth["output_prefix"] == [0, 3]
    assert sixth["output_cycle"] == [2, 0, 1, 2]
    assert any(sixth["output_cycle"][i] != sixth["output_cycle"][(i + 2) % 4] for i in range(4))
    return {"local_transitions": local, "monoid": [list(m) for m in MONOID],
            "monoid_multiplication": multiplication, "monoid_state_orbits": state_orbits,
            "literal_repeat_controls": literal_controls, "large_repeat_control": huge,
            "two_pass_constant_stream_certificates": constant_controls,
            "actual_fourth_iterate": fourth, "actual_sixth_iterate_from_fourth": sixth,
            "elapsed_seconds": time.monotonic() - started}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-itinerary-repeat-transduction.md"
    result = {"schema": "rule30.p3-itinerary-repeat-transduction.v1",
              "status": "Exact8-map input-state monoid and repeat-node transduction; no K-iterate jump bound",
              "verification": verify(),
              "source_sha256": {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (here, report)},
              "input_repetition_exponent_expanded": False,
              "uniform_small_grammar_under_K_iteration_proved": False,
              "sublinear_singleton_algorithm_proved": False}
    here.with_name("p3-itinerary-repeat-transduction.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "monoid_elements": 8, "literal_controls": 105,
                      "complete_two_pass_constant_orbits": 36,
                      "large_repeat": result["verification"]["large_repeat_control"],
                      "seconds": result["verification"]["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
