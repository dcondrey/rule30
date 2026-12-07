"""Seam-entry supply on the index-15 guarded lift, layers 5-16.

Pre-registered in PREREGISTRATION-cap18-entry-supply.md (sections 1-6, and the
section 7 addendum for depth 16). Reads lifts produced by the unmodified
two_block_guarded_lift.cpp:

    c++ -O3 -std=c++17 two_block_guarded_lift.cpp -o guarded-lift
    ./guarded-lift --base-prefix capacity18-joint-15.data/depth-04 --base-depth 4 \\
        --max-depth 15 --prefix 213 --body1 13 --seam 1213 --body2 13 --suffix 03 \\
        --initial-tape 00 --max-states 2000000 --max-block-steps 50000000 \\
        --seconds 60 --output-prefix capacity18-guarded-base4
    ./guarded-lift --base-prefix capacity18-joint-15.data/depth-12 --base-depth 12 \\
        --max-depth 16 --prefix 213 --body1 13 --seam 1213 --body2 13 --suffix 03 \\
        --initial-tape 00 --max-states 8000000 --max-block-steps 50000000 \\
        --seconds 300 --output-prefix capacity18-guarded-16

then `cap18_entry_supply.py` for the first, and for the second
`--primary capacity18-guarded-16.json --output cap18-entry-supply-16.json`.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

import numpy as np

from cap18_four_sheet_propagation import lift_lemma, monodromy_class, orbits, read_symbol
from guarded_two_block_lift_statistics import IDENTITY, accepts, compose, digest, histogram, image

HERE = Path(__file__).resolve().parent
NONE = (1 << 64)-1
GUARD_LINES = {frozenset({0, 1}), frozenset({2, 3}), frozenset({0, 3}), frozenset({1, 2})}
SELF_SUFFICIENT = ("center", "rotation")
LIFTED_CLASSES = {"rotation": ("identity", "center"), "center": ("identity", "center", "free_reflection")}
EXHAUSTIVE_DEPTHS = (4, 8, 12)
REGISTERED_GENERATIONS, OUT_OF_SAMPLE_GENERATIONS = range(4, 14), range(4, 12)
POINT_LAYER_TESTS = {"H2_point_layer_slowdown": (9, 10, 11), "H3_depth16_point_layer": (16,)}
POINT_THRESHOLD = 1.553
SCHEDULE_DEPTH = 24


def inverse(p):
    return sum(x << (2*image(p, x)) for x in range(4))


def act(p, pairs):
    return frozenset(image(p, x) for x in pairs)


def supply_type(pairs):
    """Point, z-pair {x, x+(1,0)}, guard line, or the whole fibre."""
    if len(pairs) in (1, 4):
        return "point" if len(pairs) == 1 else "fibre"
    assert len(pairs) == 2, "an orbit of the eight-element group has 1, 2 or 4 pairs"
    x, y = pairs
    return "z_pair" if x ^ y == 2 else "guard_line"


def prefix_column(depth, prefix):
    beta = int(prefix[0]) & 1
    states = np.array([1 | sum((2+beta) << (2*j+1) for j in range(depth))], dtype=np.int64)
    for symbol in prefix[1:]:
        states = read_symbol(states, int(symbol), depth)
    return int(states[0])


def column_step(q, symbol, depth):
    # PERF: scalar twin of read_symbol; its numpy overhead on one column makes the depth-24 orbit ~20x slower.
    p, a, b = q & 1, symbol >> 1, symbol & 1
    following = a
    for j in range(depth):
        old = (q >> (2*j+1)) & 3
        v = (old & 1) ^ (p | b)
        u = (old >> 1) ^ (v | a)
        following |= (2*u+v) << (2*j+1)
        p, a, b = old >> 1, u, v
    return following


def first_star_schedule(config, depth=SCHEDULE_DEPTH):
    """P_d and the entry type of every layer d <= depth, from one pass over the deepest prefix orbit."""
    start = prefix_column(depth, config["prefix"])
    orbit, q = [], start
    while True:
        orbit.append(q)
        for symbol in config["body1"]:
            q = column_step(q, int(symbol), depth)
        if q == start:
            break
    states = np.array(orbit+[start], dtype=np.int64)
    schedule, period = {}, 1
    for d in range(1, depth+1):
        low = (1 << (2*d+1))-1
        ratio = int(np.flatnonzero((states[period::period] & low) == (start & low))[0])+1
        pairs = frozenset(int(states[k*period] >> (2*d-1)) & 3 for k in range(ratio))
        assert len(pairs) == ratio
        period *= ratio
        schedule[d] = {"period": period, "ratio": ratio, "type": supply_type(pairs)}
    assert period == len(orbit)
    return schedule


def first_star_orbit(depth, old_period, config):
    """h_d, the action of body1^(old period) on the depth-d pair over the prefix column, and O_d."""
    n = depth-1
    low = (1 << (2*n+1))-1
    column = prefix_column(depth, config["prefix"])
    states = np.array([(column & low) | (y << (2*n+1)) for y in range(4)], dtype=np.int64)
    for _ in range(old_period):
        for symbol in config["body1"]:
            states = read_symbol(states, int(symbol), depth)
    assert np.all(states & low == column & low), "the old period does not close the depth-n prefix column"
    h = sum(int(states[y] >> (2*n+1)) << (2*y) for y in range(4))
    y0 = column >> (2*n+1)
    return column, h, next(frozenset(o) for o in orbits(h) if y0 in o)


def load_layer(root, layer, old_period, config):
    depth, n = layer["depth"], layer["old_depth"]
    files = layer["files"]
    data, digests = {}, {}
    for kind in ("first", "routes", "cover", "entries"):
        path = root/files[kind]["path"]
        digests[files[kind]["path"]] = digest(path)
        data[kind] = np.fromfile(path, dtype="<u8").reshape(-1, len(files[kind]["columns"]))
        assert len(data[kind]) == files[kind]["records"], (depth, kind)
    routes, cover, entries, first = data["routes"], data["cover"], data["entries"], data["first"]
    low = (1 << (2*n+1))-1
    route_states = routes[:, 0]
    assert np.all(route_states[1:] > route_states[:-1])
    terminal = routes[routes[:, 2] == 0]
    old_states = terminal[:, 0]
    assert len(old_states) == layer["old_survivors"]
    index = {int(q): i for i, q in enumerate(old_states)}
    permutation, successor, length = [], [], []
    for row in terminal:
        next_state, local = int(row[4]), int(row[5])
        i = int(np.searchsorted(route_states, np.uint64(next_state)))
        assert int(route_states[i]) == next_state
        permutation.append(compose(int(routes[i, 3]), local))
        successor.append(index[int(routes[i, 1])])
        length.append(int(routes[i, 2])+1)
    assert sorted(successor) == list(range(len(old_states)))

    projected = cover[:, 0] & np.uint64(low)
    parent = np.searchsorted(old_states, projected)
    assert np.array_equal(old_states[parent], projected)
    live = cover[:, 6] == depth
    assert int(live.sum()) == layer["survivors"]
    reach = [set() for _ in old_states]
    children = [[] for _ in old_states]
    for q, p, ok in zip(map(int, cover[:, 0]), map(int, parent), live):
        assert accepts(q, depth, config["suffix"]) == bool(ok), "cover liveness disagrees with the chronological guard"
        reach[p].add(q >> (2*n+1))
        if ok:
            children[p].append(q)
    accepted = [frozenset(s for s in range(4) if accepts(int(q) | (s << (2*n+1)), depth, config["suffix"]))
                for q in old_states]
    assert all(a in GUARD_LINES for a in accepted), "balanced guard lemma"
    assert all({q >> (2*n+1) for q in children[i]} == reach[i] & accepted[i] for i in range(len(old_states)))

    column, h, orbit = first_star_orbit(depth, old_period, config)
    assert len(orbit)*old_period == len(first) == len(entries) == layer["first_count"]
    assert [int(r[0]) for r in first if int(r[1]) == 0] == [column], "first.bin phase 0 is not the prefix column"
    supply = supply_type(orbit)
    assert np.array_equal(entries[:, 0], np.arange(len(entries)))
    assert np.array_equal(entries[:, 1], entries[:, 0] % np.uint64(old_period))
    lifts = defaultdict(list)
    for _, old_a, _, entry, _ in entries.tolist():
        lifts[old_a].append(entry)
    entry_sets, dead_phases = defaultdict(list), 0
    for rows in lifts.values():
        assert len(rows) == len(orbit)
        if rows[0] == NONE:
            assert all(e == NONE for e in rows)
            dead_phases += 1
            continue
        vertices = {e & low for e in rows}
        pairs = frozenset(e >> (2*n+1) for e in rows)
        assert NONE not in rows and len(vertices) == 1, "lifts of one old phase enter different vertices"
        assert len(pairs) == len(orbit) and supply_type(pairs) == supply, "entry set is not of the layer's type"
        entry_sets[index[vertices.pop()]].append(pairs)

    cycles, cycle_of = [], np.full(len(old_states), -1)
    for start in range(len(old_states)):
        if cycle_of[start] >= 0:
            continue
        members, transport, t, spatial, i = [], [], IDENTITY, 0, start
        while True:
            members.append(i)
            transport.append(t)
            t = compose(permutation[i], t)
            spatial += length[i]
            i = successor[i]
            if i == start:
                break
        cycle_of[members] = len(cycles)
        pulled = [act(inverse(transport[k]), pairs) for k, m in enumerate(members) for pairs in entry_sets[m]]
        assert pulled, "a cycle of G_n receives no entry"
        supplied = frozenset().union(*pulled)
        closure = frozenset().union(*[frozenset(o) for o in orbits(t) if supplied & set(o)])
        for k, m in enumerate(members):
            assert act(transport[k], closure) == reach[m], "reachable pairs are not the closure of the entries"
        cycles.append({"members": members, "monodromy": t, "length": spatial, "class": monodromy_class(t),
                       "entry_sets": len(pulled), "distinct_entry_sets": len(set(pulled)), "reach": len(closure)})
    return {
        "depth": depth, "old_depth": n, "old_states": old_states, "cover": cover, "live": live,
        "children": children, "reach": reach, "cycles": cycles, "cycle_of": cycle_of,
        "class_of": [cycles[c]["class"] for c in cycle_of], "supply": supply, "h_class": monodromy_class(h),
        "orbit_size": len(orbit), "live_old_phases": len(lifts)-dead_phases, "dead_old_phases": dead_phases,
        "entries": entries, "digests": digests,
    }


def check_against_saved(layers, manifest_dir, committed_path):
    by_old = {L["old_depth"]: L for L in layers}
    exhaustive = {}
    for depth in (d for d in EXHAUSTIVE_DEPTHS if d in by_old):
        record = json.loads((manifest_dir/f"capacity18-joint-15.data/depth-{depth:02d}.json").read_text())
        path = manifest_dir/"capacity18-joint-15.data"/record["files"]["survivors"]["path"]
        assert digest(path) == record["data_sha256"]["survivors"]
        states = np.fromfile(path, dtype="<u8").reshape(-1, 5)[:, 0]
        assert set(map(int, states)) == set(map(int, by_old[depth]["old_states"])), f"G_{depth} differs from exhaustive"
        exhaustive[str(depth)] = len(states)
    committed = json.loads(committed_path.read_text())
    identical = {}
    mine_by_depth = {L["depth"]: L for L in layers}
    for saved in committed["layers"]:
        mine = mine_by_depth[saved["depth"]]
        for kind in ("cover", "entries"):
            path = committed_path.parent/saved["files"][kind]["path"]
            assert digest(path) == saved["data_sha256"][kind]
            theirs = np.fromfile(path, dtype="<u8").reshape(-1, len(saved["files"][kind]["columns"]))
            ours = mine["cover"] if kind == "cover" else mine["entries"]
            if kind == "cover":
                assert set(map(int, theirs[:, 0])) == set(map(int, ours[:, 0])), f"cover {saved['depth']} differs"
                assert set(map(int, theirs[theirs[:, 6] == saved["depth"], 0])) == \
                    set(map(int, ours[mine["live"], 0])), f"G_{saved['depth']} differs"
            identical[f"{saved['depth']}.{kind}"] = bool(np.array_equal(theirs, ours))
    return {"exhaustive_survivor_sets_matched": exhaustive, "committed_layers_byte_identical": identical}


def check_corollaries(layer):
    """Corollaries (b) and (c) of the entry-supply lemma; returns deaths by monodromy class."""
    deaths = Counter()
    for kids, cls in zip(layer["children"], layer["class_of"]):
        if layer["supply"] == "fibre":
            assert len(kids) == 2, "a fibre layer left an old survivor without two children"
        if layer["supply"] == "z_pair":
            assert kids, "a z-pair layer killed an old survivor"
        if not kids:
            assert cls not in SELF_SUFFICIENT, "a survivor on a z or rotation cycle died"
            assert cls != "fixing_reflection" or layer["supply"] == "point"
            deaths[cls] += 1
    return dict(sorted(deaths.items()))


def z_share(classes, among):
    """Zero when no child survivor lies in `among`: the child layer then has no z cycle at all."""
    counts = Counter(c for c in classes if c in among)
    return counts["center"]/sum(counts.values()) if counts else 0.0


def self_sufficient_inheritance(parent, child):
    """H1 for one generation: parents on z or rotation cycles, children's cycles read at the next layer.

    The registered floor draws every child from identity-or-z cycles. The lift lemma confines only a
    rotation's children there: a z cycle's children lie on translation cycles, and the two free
    reflections are the translations by (0,1) and (1,1), so the corrected floor includes them."""
    child_index = {int(q): i for i, q in enumerate(child["old_states"])}
    registered = z_share(child["class_of"], LIFTED_CLASSES["rotation"])
    corrected = {cls: z_share(child["class_of"], among) for cls, among in LIFTED_CLASSES.items()}
    tested, failures = 0, []
    floors = {"registered": [0.0, 1.0], "corrected": [0.0, 1.0]}
    transitions = defaultdict(Counter)
    for i, cls in enumerate(parent["class_of"]):
        kids = [child["class_of"][child_index[q]] for q in parent["children"][i]]
        transitions[cls].update(kids or ["none"])
        if cls not in SELF_SUFFICIENT:
            continue
        assert kids and all(k in LIFTED_CLASSES[cls] for k in kids), "lift lemma of section 7"
        tested += 1
        for name, rate in (("registered", registered), ("corrected", corrected[cls])):
            miss = (1-rate)**len(kids)
            floors[name][0] += miss
            floors[name][1] *= 1-miss
        if not any(k in SELF_SUFFICIENT for k in kids):
            failures.append({"parent_state": int(parent["old_states"][i]), "parent_class": cls, "children": kids})
    return {
        "generation": f"G_{parent['old_depth']} -> G_{child['old_depth']}",
        "registered": parent["old_depth"] in REGISTERED_GENERATIONS,
        "out_of_sample": parent["old_depth"] in OUT_OF_SAMPLE_GENERATIONS,
        "parents_tested": tested,
        "failures": len(failures),
        "floor_registered": {"child_z_share_among_identity_or_z": registered,
                             "expected_failures_if_independent": floors["registered"][0],
                             "probability_of_zero_failures_if_independent": floors["registered"][1]},
        "floor_corrected": {"child_z_share_by_parent_class": corrected,
                            "expected_failures_if_independent": floors["corrected"][0],
                            "probability_of_zero_failures_if_independent": floors["corrected"][1]},
        "failing_parents": failures,
        "exploratory_parent_class_to_child_classes": {k: dict(sorted(v.items())) for k, v in sorted(transitions.items())},
    }


def layer_summary(layer):
    cycles = layer["cycles"]
    return {
        "depth": layer["depth"],
        "supply_type": layer["supply"],
        "first_star_monodromy_class": layer["h_class"],
        "period_ratio": layer["orbit_size"],
        "old_phases_live_dead": [layer["live_old_phases"], layer["dead_old_phases"]],
        "old_survivors": len(layer["old_states"]),
        "survivors": int(layer["live"].sum()),
        "offspring_mean": int(layer["live"].sum())/len(layer["old_states"]),
        "deaths_by_monodromy_class": check_corollaries(layer),
        "old_survivors_by_monodromy_class": histogram(layer["class_of"]),
        "cycles_by_monodromy_class": histogram(c["class"] for c in cycles),
        "reachable_pair_count_histogram": histogram(map(len, layer["reach"])),
        "children_histogram": histogram(map(len, layer["children"])),
        "entry_sets_per_cycle_histogram": histogram(c["entry_sets"] for c in cycles),
        "distinct_entry_sets_per_cycle_histogram": histogram(c["distinct_entry_sets"] for c in cycles),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--primary", type=Path, default=HERE/"capacity18-guarded-base4.json")
    parser.add_argument("--committed", type=Path, default=HERE/"capacity18-guarded-15.json")
    parser.add_argument("--output", type=Path, default=HERE/"cap18-entry-supply.json")
    args = parser.parse_args()
    primary = json.loads(args.primary.read_text())
    config = primary["config"]
    first, last = config["base_depth"]+1, primary["last_completed_depth"]
    assert primary["stop_reason"] == "depth_cap"
    assert [layer["depth"] for layer in primary["layers"]] == list(range(first, last+1))
    periods = [primary["base"]["first_count"]]+[layer["first_count"] for layer in primary["layers"]]
    root = args.primary.resolve().parent
    layers = [load_layer(root, layer, old_period, config) for layer, old_period in zip(primary["layers"], periods)]
    saved = check_against_saved(layers, HERE, args.committed)
    schedule = first_star_schedule(config)
    for record, layer in zip(primary["layers"], layers):
        entry = schedule[layer["depth"]]
        assert (entry["period"], entry["ratio"], entry["type"]) == \
            (record["first_count"], layer["orbit_size"], layer["supply"]), "schedule disagrees with the lift"
    for depth in EXHAUSTIVE_DEPTHS+(16,):
        record = json.loads((HERE/f"capacity18-joint-15.data/depth-{depth:02d}.json").read_text())
        assert schedule[depth]["period"] == record["first_period"], "schedule disagrees with the exhaustive closure"
    summaries = [layer_summary(layer) for layer in layers]
    by_depth = {s["depth"]: s for s in summaries}
    if 8 in by_depth:
        assert by_depth[8]["old_survivors"] == 31, "fibre layer 8 predicts |G_7| = 31"
    lemma = [lift_lemma(p, c) for p, c in zip(layers, layers[1:])]
    assert all(g["violations"] == 0 for g in lemma)
    inheritance = [self_sufficient_inheritance(p, c) for p, c in zip(layers, layers[1:])]
    point_tests = {}
    for name, depths in POINT_LAYER_TESTS.items():
        if all(d in by_depth for d in depths):
            means = {str(d): by_depth[d]["offspring_mean"] for d in depths}
            point_tests[name] = {"offspring_means": means, "threshold": POINT_THRESHOLD,
                                 "killed": any(m >= POINT_THRESHOLD for m in means.values())}
    result = {
        "schema": "rule30.cap18-entry-supply.v1",
        "preregistration": "PREREGISTRATION-cap18-entry-supply.md",
        "source_sha256": {name: digest(HERE/name) for name in (
            Path(__file__).name, "cap18_four_sheet_propagation.py", "guarded_two_block_lift_statistics.py",
            "two_block_guarded_lift.cpp", "two_block_column_orbit.cpp")},
        "primary_sha256": digest(args.primary),
        "base_manifest_sha256": digest(Path(primary["base_manifest"])),
        "data_sha256": {k: v for layer in layers for k, v in layer["digests"].items()},
        "validation": {
            "run": f"layers {first}-{last} complete, stop_reason depth_cap",
            **saved,
            "entry_sets_of_layer_type": "all live old phases, every layer",
            "reachable_pairs_equal_entry_closure": "every cycle, every layer",
            "every_cycle_has_an_entry": True,
            "deaths_at_fibre_and_z_pair_layers": sum(sum(s["deaths_by_monodromy_class"].values()) for s in summaries
                                                     if s["supply_type"] in ("fibre", "z_pair")),
            "no_death_on_z_or_rotation_cycles": True,
            "lift_lemma_violations": 0,
            "schedule_matches_lifted_layers_and_exhaustive_first_periods": [4, 8, 12, 16],
        },
        "first_star_schedule": {str(d): entry for d, entry in schedule.items()},
        "H1_self_sufficient_inheritance": {
            "generations": inheritance,
            "failures_registered_out_of_sample": sum(g["failures"] for g in inheritance
                                                     if g["registered"] and g["out_of_sample"]),
            "failures_registered_in_sample": sum(g["failures"] for g in inheritance
                                                 if g["registered"] and not g["out_of_sample"]),
            "killed": any(g["failures"] for g in inheritance if g["registered"]),
        },
        **point_tests,
        "exploratory_layers": summaries,
        "exploratory_lift_transitions": [{"generation": g["generation"], **t} for g, t in zip(inheritance, lemma)],
        "scope": f"Layers {first}-{last} of the index-15 guarded lift from the exhaustive depth-{first-1} base. "
                 "The hypotheses are finite screens; none decides uniform or individual mortality, and a "
                 "common-depth certificate needs depth at least 32.",
    }
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result["validation"], indent=1))
    for g in inheritance:
        print(g["generation"], "oos" if g["out_of_sample"] else "in", "tested", g["parents_tested"], "failures",
              g["failures"], "floors %.2f %.2f" % (g["floor_registered"]["expected_failures_if_independent"],
                                                  g["floor_corrected"]["expected_failures_if_independent"]))
    print("H1 killed", result["H1_self_sufficient_inheritance"]["killed"], "|", json.dumps(point_tests))
    for s in summaries:
        print(s["depth"], s["supply_type"], s["old_survivors"], "->", s["survivors"], "mean %.3f" % s["offspring_mean"],
              "deaths", s["deaths_by_monodromy_class"])


if __name__ == "__main__":
    main()
