"""Does a four-sheet index-15 survivor always have a four-sheet child?

Pre-registered in PREREGISTRATION-cap18-four-sheet-propagation.md. Reads the
completed layers of capacity18-guarded-15.json and computes no new orbit.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import itertools
import json
from pathlib import Path

import numpy as np

import guarded_two_block_lift_statistics as stats
from guarded_two_block_lift_statistics import IDENTITY, accepts, compose, digest, histogram, permutation_order

HERE = Path(__file__).resolve().parent


def load_layer(root, layer, suffix):
    depth, old_depth = layer["depth"], layer["old_depth"]
    paths = {kind: root / layer["files"][kind]["path"] for kind in ("routes", "cover")}
    for kind, path in paths.items():
        if digest(path) != layer["data_sha256"][kind]:
            raise SystemExit(f"{path} does not match the manifest sha256")
    routes = np.fromfile(paths["routes"], dtype="<u8").reshape(-1, 6)
    cover = np.fromfile(paths["cover"], dtype="<u8").reshape(-1, 8)
    route_states = routes[:, 0]
    assert np.all(route_states[1:] > route_states[:-1])
    terminal = routes[routes[:, 2] == 0]
    old_states = terminal[:, 0]
    projected = cover[:, 0] & np.uint64((1 << (2*old_depth+1))-1)
    parent = np.searchsorted(old_states, projected)
    assert np.array_equal(old_states[parent], projected)
    sheets = np.bincount(parent, minlength=len(old_states))
    live = cover[:, 6] == depth
    guard = np.array([accepts(int(q), depth, suffix) for q in cover[:, 0]])
    assert np.array_equal(guard, live), "cover liveness disagrees with the chronological guard"
    live_sheets = np.bincount(parent[live], minlength=len(old_states))
    successor, permutation, length = [], [], []
    for row in terminal:
        _, _, _, _, next_state, local = map(int, row)
        i = int(np.searchsorted(route_states, np.uint64(next_state)))
        assert int(route_states[i]) == next_state
        permutation.append(compose(int(routes[i, 3]), local))
        length.append(int(routes[i, 2])+1)
        target = int(np.searchsorted(old_states, routes[i, 1]))
        assert old_states[target] == routes[i, 1]
        successor.append(target)
    assert sorted(successor) == list(range(len(old_states)))
    order = np.zeros(len(old_states), dtype=int)
    cycle_of = np.full(len(old_states), -1)
    cycles = []
    for start in range(len(old_states)):
        if order[start]:
            continue
        cycle, i, p, spatial = [], start, IDENTITY, 0
        while True:
            cycle.append(i)
            p = compose(permutation[i], p)
            spatial += length[i]
            i = successor[i]
            if i == start:
                break
        order[cycle] = permutation_order(p)
        cycle_of[cycle] = len(cycles)
        cycles.append({"members": cycle, "monodromy": p, "length": spatial})
    return {
        "depth": depth, "old_depth": old_depth, "old_states": old_states, "cover_states": cover[:, 0],
        "parent": parent, "sheets": sheets, "live": live, "live_sheets": live_sheets, "order": order,
        "cycle_orders": [permutation_order(c["monodromy"]) for c in cycles],
        "cycle_of": cycle_of, "cycles": cycles,
    }


CENTER = sum((x ^ 2) << (2*x) for x in range(4))


def monodromy_class(p):
    """Conjugacy class in the eight-element affine group; CENTER is (a,b) -> (a+1,b)."""
    order = permutation_order(p)
    if order == 1:
        return "identity"
    if order == 4:
        return "rotation"
    if p == CENTER:
        return "center"
    fixed = sum(stats.image(p, x) == x for x in range(4))
    return "fixing_reflection" if fixed == 2 else "free_reflection"


def lift_coefficient_t(p):
    e = stats.image(p, 0) >> 1
    return (stats.image(p, 1) >> 1) ^ e


def violates_lift_lemma(orbit_size, center_invariant, lifted, even=True):
    """Lift lemma: a four-point orbit lifts to a translation (t = 0) at any word length.
    At even length every CENTER-invariant orbit lifts to a translation, and a
    four-point orbit to the identity or CENTER."""
    if orbit_size == 4 and lift_coefficient_t(lifted) != 0:
        return True
    if not even:
        return False
    if center_invariant and lift_coefficient_t(lifted) != 0:
        return True
    return orbit_size == 4 and lifted not in (IDENTITY, CENTER)


def orbits(p):
    seen, result = set(), []
    for x in range(4):
        if x not in seen:
            orbit = [x]
            while stats.image(p, orbit[-1]) != x:
                orbit.append(stats.image(p, orbit[-1]))
            seen.update(orbit)
            result.append(orbit)
    return result


def lift_lemma(parent_layer, child_layer):
    """Every saved child cycle against the parent cycle it lifts; traversals = |O|."""
    mask = np.uint64((1 << (2*parent_layer["old_depth"]+1))-1)
    transitions, violations = Counter(), 0
    for cycle in child_layer["cycles"]:
        projected = child_layer["old_states"][cycle["members"]] & mask
        parent_index = np.searchsorted(parent_layer["old_states"], projected)
        assert np.array_equal(parent_layer["old_states"][parent_index], projected)
        parent_cycles = set(parent_layer["cycle_of"][parent_index].tolist())
        assert len(parent_cycles) == 1, "a child cycle projects onto two parent cycles"
        parent = parent_layer["cycles"][parent_cycles.pop()]
        traversals, remainder = divmod(cycle["length"], parent["length"])
        assert remainder == 0 and traversals in (1, 2, 4)
        parent_class = monodromy_class(parent["monodromy"])
        center_invariant = traversals == 4 or (traversals == 2 and parent_class in ("center", "fixing_reflection"))
        violations += violates_lift_lemma(traversals, center_invariant, cycle["monodromy"])
        transitions[f"{parent_class}/{traversals}->{monodromy_class(cycle['monodromy'])}"] += 1
    return {"child_cycles": len(child_layer["cycles"]), "violations": violations,
            "transitions": dict(sorted(transitions.items()))}


def affine(t, e, c):
    return sum((2*((x >> 1) ^ (t*(x & 1)) ^ e) + ((x & 1) ^ c)) << (2*x) for x in range(4))


def layer_map(p, a, b):
    """One scanned symbol on a pair whose incoming constants are p, a, b."""
    c = p | b
    return affine(1 ^ a, a ^ ((1 ^ a) & c), c)


def two_layer_transitions():
    """Lifted classes over two consecutive pairs driven by arbitrary constants from below, by word-length parity."""
    letters = []
    for p, a, b in itertools.product((0, 1), repeat=3):
        lower = layer_map(p, a, b)
        upper = []
        for y in range(4):
            v = (y & 1) ^ (p | b)
            u = (y >> 1) ^ (v | a)
            assert stats.image(lower, y) == 2*u+v, "layer_map disagrees with the column scan"
            upper.append(layer_map(y >> 1, u, v))
        letters.append((lower, upper))
    start = (IDENTITY, (IDENTITY,)*4, 0)
    seen, frontier = {start}, [start]
    while frontier:
        following = []
        for lower_total, upper_total, parity in frontier:
            for lower, upper in letters:
                state = (compose(lower, lower_total),
                         tuple(compose(upper[stats.image(lower_total, x)], upper_total[x]) for x in range(4)),
                         parity ^ 1)
                if state not in seen:
                    seen.add(state)
                    following.append(state)
        frontier = following
    transitions, violations = {"even": Counter(), "odd": Counter()}, 0
    for lower_total, upper_total, parity in seen:
        length = "odd" if parity else "even"
        for orbit in orbits(lower_total):
            lifted = IDENTITY
            for y in orbit:
                lifted = compose(upper_total[y], lifted)
            violations += violates_lift_lemma(len(orbit), {y ^ 2 for y in orbit} == set(orbit), lifted, not parity)
            transitions[length][f"{monodromy_class(lower_total)}/{len(orbit)}->{monodromy_class(lifted)}"] += 1
    return {"reachable_states": len(seen), "violations": violations,
            "transitions": {k: dict(sorted(v.items())) for k, v in transitions.items()}}


def read_symbol(states, symbol, depth):
    """The column scan of accepts(), vectorized over int64 states."""
    p, a, b = states & 1, np.full_like(states, symbol >> 1), np.full_like(states, symbol & 1)
    following = a.copy()
    for j in range(depth):
        old = (states >> (2*j+1)) & 3
        v = (old & 1) ^ (p | b)
        u = (old >> 1) ^ (v | a)
        following |= (2*u+v) << (2*j+1)
        p, a, b = old >> 1, u, v
    return following


def block_transitions(max_depth):
    """Lifted classes of the pure (13) block over every depth-n column of the A_0 = 1 slice."""
    per_depth, violations = {}, 0
    for n in range(1, max_depth+1):
        depth = n+2
        states = (np.arange(1 << (2*depth), dtype=np.int64) << 1) | 1
        step = read_symbol(read_symbol(states, 1, depth), 3, depth)
        assert np.all(step & 1 == 1)
        step >>= 1
        assert np.array_equal(np.sort(step), np.arange(len(step)))
        powers = [step]
        for _ in range(2*depth):
            powers.append(powers[-1][powers[-1]])
        low = (1 << (2*n))-1
        columns = np.arange(low+1, dtype=np.int64)
        period_log = np.full(len(columns), -1)
        for k, power in enumerate(powers):
            period_log[((power[columns] & low) == columns) & (period_log < 0)] = k
        assert period_log.min() >= 0 and period_log.max()+2 < len(powers)
        transitions = Counter()
        for q, k in zip(columns.tolist(), period_log.tolist()):
            monodromy = sum(((int(powers[k][q | (x << (2*n))]) >> (2*n)) & 3) << (2*x) for x in range(4))
            for orbit in orbits(monodromy):
                power, z, lifted = powers[k+len(orbit).bit_length()-1], orbit[0], 0
                for y in range(4):
                    image = int(power[q | (z << (2*n)) | (y << (2*n+2))])
                    assert image & low == q and (image >> (2*n)) & 3 == z
                    lifted |= ((image >> (2*n+2)) & 3) << (2*y)
                violations += violates_lift_lemma(len(orbit), {y ^ 2 for y in orbit} == set(orbit), lifted)
                transitions[f"{monodromy_class(monodromy)}/{len(orbit)}->{monodromy_class(lifted)}"] += 1
        per_depth[str(n)] = dict(sorted(transitions.items()))
    return {"depths": per_depth, "violations": violations}


def check_statistics(layer, saved):
    measured = {
        "reachable_sheet_count_histogram": histogram(map(int, layer["sheets"])),
        "successful_sheet_count_histogram": histogram(map(int, layer["live_sheets"])),
        "cycle_monodromy_order_histogram": histogram(layer["cycle_orders"]),
        "order4_cycle_old_survivors": int((layer["order"] == 4).sum()),
    }
    for key, value in measured.items():
        assert value == saved[key], (layer["depth"], key, value, saved[key])


def invariant(parents, children, holds):
    """Parents satisfying `holds` whose children all fail it, against independence."""
    child_rate = float(np.mean([holds(c) for c in children["all"]]))
    tested, failures, expected, zero_failure_probability = 0, [], 0.0, 1.0
    for i, kids in parents:
        tested += 1
        miss = (1-child_rate)**len(kids)
        expected += miss
        zero_failure_probability *= 1-miss
        if not any(holds(k) for k in kids):
            failures.append(i)
    return {
        "parents_tested": tested,
        "failures": len(failures),
        "child_layer_base_rate": child_rate,
        "expected_failures_if_independent": expected,
        "probability_of_zero_failures_if_independent": zero_failure_probability,
    }, failures


def generation(parent_layer, child_layer):
    live_states = parent_layer["cover_states"][parent_layer["live"]]
    assert set(map(int, live_states)) == set(map(int, child_layer["old_states"])), \
        "live states of the parent layer are not the next layer's old survivors"
    child_index = np.searchsorted(child_layer["old_states"], live_states)
    children = defaultdict(list)
    for p, c in zip(parent_layer["parent"][parent_layer["live"]], child_index):
        children[int(p)].append(int(c))
    sheets, order = parent_layer["sheets"], parent_layer["order"]
    child_sheets, child_order = child_layer["sheets"], child_layer["order"]
    n = len(parent_layer["old_states"])
    for i in range(n):
        if sheets[i] == 4:
            assert len(children[i]) == 2, "balanced guard lemma violated"
    everyone = {"all": range(len(child_layer["old_states"]))}

    def kids_of(pred):
        return [(i, children[i]) for i in range(n) if pred(i)]

    four, four_failures = invariant(kids_of(lambda i: sheets[i] == 4), everyone,
                                    lambda c: child_sheets[c] == 4)
    three, _ = invariant(kids_of(lambda i: sheets[i] >= 3), everyone,
                         lambda c: child_sheets[c] >= 3)
    cyclic, _ = invariant(kids_of(lambda i: order[i] == 4), everyone,
                          lambda c: child_order[c] == 4)
    cyclic["note"] = ("Every failure is forced by the lift lemma (RESULTS-guarded-two-block-lift.md section 7), "
                      "so the independence expectation does not apply to this row.")
    table = defaultdict(Counter)
    for i in range(n):
        kids = sorted(int(child_sheets[c]) for c in children[i])
        table[int(sheets[i])][",".join(map(str, kids)) or "none"] += 1
    return {
        "parent_old_depth": parent_layer["depth"]-1,
        "child_old_depth": child_layer["depth"]-1,
        "parents": n,
        "children": len(child_layer["old_states"]),
        "four_sheet_invariant": four,
        "four_sheet_failures": [
            {
                "parent_state": int(parent_layer["old_states"][i]),
                "parent_cycle_order": int(order[i]),
                "children": [{"state": int(child_layer["old_states"][c]),
                              "sheets": int(child_sheets[c]),
                              "cycle_order": int(child_order[c])} for c in children[i]],
            }
            for i in four_failures
        ],
        "exploratory_three_or_more_sheet_invariant": three,
        "exploratory_order4_cycle_invariant": cyclic,
        "exploratory_children_sheets_by_parent_sheets": {
            str(k): dict(sorted(v.items())) for k, v in sorted(table.items())
        },
        "post_hoc_lift_lemma_check": lift_lemma(parent_layer, child_layer),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--primary", type=Path, default=HERE / "capacity18-guarded-15.json")
    parser.add_argument("--statistics", type=Path, default=HERE / "capacity18-guarded-15.statistics.json")
    parser.add_argument("--output", type=Path, default=HERE / "cap18-four-sheet-propagation.json")
    parser.add_argument("--block-depth", type=int, default=8)
    args = parser.parse_args()
    assert violates_lift_lemma(4, True, affine(1, 0, 1)) and violates_lift_lemma(2, True, affine(1, 0, 0))
    assert violates_lift_lemma(4, True, affine(0, 0, 1)) and not violates_lift_lemma(2, True, affine(0, 1, 1))
    assert violates_lift_lemma(4, True, affine(1, 0, 1), False) and not violates_lift_lemma(4, True, affine(0, 0, 1), False)
    assert not violates_lift_lemma(2, True, affine(1, 0, 0), False)
    assert affine(0, 1, 0) == CENTER and permutation_order(affine(1, 1, 1)) == 4
    primary = json.loads(args.primary.read_text())
    saved = {layer["depth"]: layer for layer in json.loads(args.statistics.read_text())["layers"]}
    suffix = primary["config"]["suffix"]
    layers = [load_layer(args.primary.resolve().parent, layer, suffix) for layer in primary["layers"]]
    for layer in layers:
        check_statistics(layer, saved[layer["depth"]])
    result = {
        "schema": "rule30.cap18-four-sheet-propagation.v1",
        "preregistration": "PREREGISTRATION-cap18-four-sheet-propagation.md",
        "source_sha256": digest(__file__),
        "statistics_module_sha256": digest(stats.__file__),
        "primary_sha256": digest(args.primary),
        "statistics_sha256": digest(args.statistics),
        "preconditions": "manifest hashes, live-state join, from-scratch guard, balanced guard and saved histograms all checked",
        "generations": [generation(p, c) for p, c in zip(layers, layers[1:])],
        "post_hoc_two_layer_algebra": two_layer_transitions(),
        "post_hoc_block13_all_columns": block_transitions(args.block_depth),
        "scope": "Two finite generations of the index-15 guarded lift. A failure refutes the stated invariant; no failure is a screen, not a proof, and neither decides uniform or individual mortality. The lift-lemma checks are post hoc validation of a proved lemma.",
    }
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    for g in result["generations"]:
        print(g["parent_old_depth"], "->", g["child_old_depth"], json.dumps(g["four_sheet_invariant"]),
              "lemma violations", g["post_hoc_lift_lemma_check"]["violations"])
    print("two-layer algebra violations", result["post_hoc_two_layer_algebra"]["violations"],
          "block (13) violations", result["post_hoc_block13_all_columns"]["violations"])


if __name__ == "__main__":
    main()
