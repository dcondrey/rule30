"""Exact partial block model for the five-phase Rule 30 moving ether.

The proved model assumes every site 8j+7 stays zero at every time under
K(a)_x = a_(x-2) XOR (a_(x-1) OR a_x). It is not a model of all defects.
"""
from __future__ import annotations
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = (7, 19, 123, 18, 126)


def block_step(state, previous_y, rule=30):
    output = 0
    for j in range(8):
        a = previous_y if j == 0 else 0 if j == 1 else (state >> (j - 2)) & 1
        b = 0 if j == 0 else (state >> (j - 1)) & 1
        c = (state >> j) & 1
        output |= ((rule >> (4 * a + 2 * b + c)) & 1) << j
    return output


def y(state):
    return (state >> 6) & 1


def prune(states, edges):
    live, counts = set(states), [len(states)]
    while True:
        new = {s for s in live if any(v in live for v in edges[s])}
        if new == live:
            return live, counts
        live = new
        counts.append(len(live))


def main():
    # Three successive zero-separator equations yield the following 16 states.
    states = set()
    for a, c, d, z in itertools.product((0, 1), repeat=4):
        b = d | (c & (1 - z))
        states.add(a + 2*b + 4*c + 8*d*z + 16*d + 96*z)
    calibrated = set()
    for s in range(128):
        for drive in itertools.product((0, 1), repeat=3):
            v = s
            for bit in drive:
                v = block_step(v, bit)
                if v & 128:
                    break
            else:
                calibrated.add(s)
    assert calibrated == states
    edges = {s: {block_step(s, b) for b in (0, 1)} & states for s in states}
    live, counts = prune(states, edges)
    assert live == {0, 1, 7, 18, 19, 96, 101, 123, 126}
    transition = {(s, b): block_step(s, b) for s in live for b in (0, 1)
                  if block_step(s, b) in live}

    def extend(defects, initial):
        # Driver is y(BASE_t) XOR 1_{t in defects}; after the last defect,
        # phase and state form a finite autonomous system of 5*9 states.
        t, s, seen, history = 0, initial, set(), []
        onset = max(defects, default=-1) + 1
        while True:
            if t >= onset:
                key = (t % 5, s)
                if key in seen:
                    assert all(history[u] == BASE[u % 5]
                               for u in range(len(history)-5, len(history)))
                    return dict(initial=initial, status='infinite',
                                output_defects=[u for u, v in enumerate(history)
                                                if y(v) != y(BASE[u % 5])],
                                states=history)
                seen.add(key)
            history.append(s)
            b = y(BASE[t % 5]) ^ int(t in defects)
            s = transition.get((s, b))
            if s is None:
                return dict(initial=initial, status='dead',
                            failed_update_time=t, states=history)
            t += 1

    drives = []
    for defects in ((), (0,), (2,)):
        results = [extend(defects, s) for s in sorted(live)]
        good = [(r['initial'], r['output_defects']) for r in results
                if r['status'] == 'infinite']
        expected = {(): [(7, []), (123, [0])], (0,): [(0, [2])], (2,): []}[defects]
        assert good == expected
        drives.append(dict(input_defects=defects, results=results))

    active = set(BASE)
    pairs = set(itertools.product(active, repeat=2))
    pair_edges = {v: set() for v in pairs}
    for a, b in pairs:
        for bit in (0, 1):
            if (a, bit) in transition and (b, y(a)) in transition:
                v = transition[a, bit], transition[b, y(a)]
                if v in pairs:
                    pair_edges[a, b].add(v)
    pair_live, pair_counts = prune(pairs, pair_edges)
    assert pair_counts == [25, 18, 13, 9, 7]
    assert all(a == b for v in pair_live for a, b in pair_edges[v] & pair_live)
    assert [block_step(s, y(s)) for s in BASE] == list(BASE[1:] + BASE[:1])
    # Independent input bits are an overapproximation of two block traces
    # separated by a half-period. No infinite complementary-first-bit pair
    # survives even in this larger graph.
    temporal = {s: {v for (u, bit), v in transition.items() if u == s and v in active}
                for s in active}
    complementary = {(a, b) for a in active for b in active if (a ^ b) & 1}
    complementary_edges = {
        (a, b): {(u, v) for u in temporal[a] for v in temporal[b] if (u, v) in complementary}
        for a, b in complementary}
    complementary_live, complementary_counts = prune(complementary, complementary_edges)
    assert not complementary_live
    assert complementary_counts == [12, 10, 6, 2, 0]
    assert block_step(85, y(85), rule=90) == 0
    assert 85 not in states
    result = dict(
        evidence='U reduction, C exact finite-state arithmetic; restricted separator class only',
        base_cycle=BASE, symbolic_states=sorted(states),
        complete_local_calibration=dict(initial_states=128, drives_per_state=8),
        state_pruning_counts=counts, live_states=sorted(live),
        transitions=[dict(state=s, input=b, next=v) for (s, b), v in sorted(transition.items())],
        constant_one_pair_graph=dict(vertices=25, edges=sum(map(len, pair_edges.values())),
                                     pruning_counts=pair_counts, live_pairs=sorted(pair_live)),
        complementary_first_bit_graph=dict(vertices=12,
                                            edges=sum(map(len, complementary_edges.values())),
                                            pruning_counts=complementary_counts),
        full_time_driver_transducer=drives,
        rule90_counterexample=dict(initial_block=85, next_block=0,
                                   violates_rule30_state_classification=True),
    )
    (HERE / 'ether-separators.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
