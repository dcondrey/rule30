"""Parameter mass of the index-15 guarded-lift survivors, layers 5-16, against the lifetime census.

The mass of a depth-n column is the density of parameter pairs reaching it: a uniform modulo the first-star
period P_n, then b uniform modulo the length of that phase's body2 orbit. Both are powers of two, so mass is
the limiting fraction of any box a < 2^i, b < 2^j, and the census box a < 2^11, b < 2^16 measures it exactly
while P_n <= 2^11 and every survivor-carrying orbit has length at most 2^16 (asserted, through depth 16).

Checks the survivor-mass lemma of RESULTS-guarded-two-block-lift.md section 9 on every old phase of every
saved layer, and embeds the first-star schedule written by first_star_schedule.cpp:

    c++ -O3 -std=c++17 first_star_schedule.cpp -o first-star-schedule
    ./first-star-schedule 38 213 13 > cap18-first-star-schedule.txt

Reads the lifts named in cap18_entry_supply.py; its docstring regenerates their sidecars in about 10 s.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from cap18_entry_supply import GUARD_LINES, NONE, first_star_orbit, first_star_schedule, inverse, supply_type
from cap18_four_sheet_propagation import monodromy_class, orbits
from guarded_two_block_lift_statistics import IDENTITY, accepts, compose, digest, image

HERE = Path(__file__).resolve().parent
SELF_SUFFICIENT = ("center", "rotation")
HALVING_LAYERS = ("z_pair", "fibre")
CENSUS_BOX = (11, 16)
RUNS = ("capacity18-guarded-base4.json", "capacity18-guarded-16.json")
CERTIFIED_SIDECARS = ("cap18-entry-supply.json", "cap18-entry-supply-16.json")
SCHEDULE = "cap18-first-star-schedule.txt"
HALF, QUARTERS = Fraction(1, 2), {Fraction(1, 4), Fraction(3, 4)}


def translation_part(p):
    """(t, c) of (a,b) -> (a+t*b+e, b+c): t = 0 is a translation, t = c = 1 a rotation."""
    e, c = image(p, 0) >> 1, image(p, 0) & 1
    return (image(p, 1) >> 1) ^ e, c


def load(root, layer, old_period, config, certified):
    depth, n = layer["depth"], layer["old_depth"]
    files = layer["files"]
    for kind in ("routes", "cover", "entries"):
        assert digest(root/files[kind]["path"]) == certified[files[kind]["path"]], f"{files[kind]['path']} changed"
    data = {kind: np.fromfile(root/files[kind]["path"], dtype="<u8").reshape(-1, len(files[kind]["columns"]))
            for kind in ("routes", "cover", "entries")}
    routes, cover, entries = data["routes"], data["cover"], data["entries"]
    low = (1 << (2*n+1))-1
    route_states = routes[:, 0]
    terminal = routes[routes[:, 2] == 0]
    old = terminal[:, 0]
    index = {int(q): i for i, q in enumerate(old)}
    permutation, successor, length = [], [], []
    for row in terminal:
        next_state, local = int(row[4]), int(row[5])
        i = int(np.searchsorted(route_states, np.uint64(next_state)))
        assert int(route_states[i]) == next_state
        permutation.append(compose(int(routes[i, 3]), local))
        successor.append(index[int(routes[i, 1])])
        length.append(int(routes[i, 2])+1)
    accepted = [frozenset(s for s in range(4) if accepts(int(q) | (s << (2*n+1)), depth, config["suffix"]))
                for q in old]
    assert all(a in GUARD_LINES for a in accepted)
    reach, children = defaultdict(set), defaultdict(set)
    parent = np.searchsorted(old, cover[:, 0] & np.uint64(low))
    for q, p, live in zip(map(int, cover[:, 0]), map(int, parent), cover[:, 6] == depth):
        reach[p].add(q >> (2*n+1))
        if live:
            children[p].add(q >> (2*n+1))
    _, _, orbit = first_star_orbit(depth, old_period, config)
    assert len(entries) == len(orbit)*old_period
    cycle_of, position, cycles = {}, {}, []
    for start in range(len(old)):
        if start in cycle_of:
            continue
        members, transport, t, spatial, i = [], [], IDENTITY, 0, start
        while True:
            cycle_of[i], position[i] = len(cycles), len(members)
            members.append(i)
            transport.append(t)
            t = compose(permutation[i], t)
            spatial += length[i]
            i = successor[i]
            if i == start:
                break
        cycles.append({"members": members, "transport": transport, "monodromy": t, "length": spatial,
                       "class": monodromy_class(t), "tc": translation_part(t), "phases": defaultdict(list)})
    for _, old_a, _, entry, _ in entries.tolist():
        if entry != NONE:
            v = index[entry & low]
            cycle = cycles[cycle_of[v]]
            cycle["phases"][old_a].append(image(inverse(cycle["transport"][position[v]]), entry >> (2*n+1)))
    return {"depth": depth, "n": n, "old": old, "accepted": accepted, "reach": reach, "children": children,
            "cycles": cycles, "cycle_of": cycle_of, "position": position, "period": len(entries),
            "old_period": old_period, "supply": supply_type(frozenset(orbit))}


def spread(pairs, monodromy, weight):
    """Mass of the new phases over one old phase: each spreads uniformly over its monodromy orbit."""
    mass = [Fraction(0)]*4
    for y in pairs:
        orbit = next(o for o in orbits(monodromy) if y in o)
        for x in orbit:
            mass[x] += weight/len(orbit)
    return mass


def checked_kept_fraction(layer, cycle, pairs, kept):
    """The lemma's cases for one old phase at one column; returns nothing, raises on a violation."""
    if layer["supply"] in HALVING_LAYERS or cycle["class"] in SELF_SUFFICIENT:
        assert kept == HALF, "survivor-mass lemma: a z-invariant column kept other than half"
    elif layer["supply"] == "guard_line" and cycle["class"] == "fixing_reflection":
        assert kept in QUARTERS, "a fixing reflection at a guard-line layer kept other than 1/4 or 3/4"
    elif layer["supply"] == "guard_line" and cycle["class"] == "free_reflection":
        if frozenset(pairs) not in map(frozenset, orbits(cycle["monodromy"])):
            assert kept == HALF, "a free reflection transverse to its entry line kept other than half"


def column_masses(layer):
    columns, phase_fractions = [], Counter()
    for i, _ in enumerate(layer["old"]):
        cycle = layer["cycles"][layer["cycle_of"][i]]
        transport = cycle["transport"][layer["position"][i]]
        weight = Fraction(1, layer["period"]*cycle["length"])
        accepted_at_start = {image(inverse(transport), x) for x in layer["accepted"][i]}
        total, kept, support = Fraction(0), Fraction(0), set()
        for pairs in cycle["phases"].values():
            mass = spread(pairs, cycle["monodromy"], weight)
            phase_total, phase_kept = sum(mass), sum(mass[x] for x in accepted_at_start)
            checked_kept_fraction(layer, cycle, pairs, phase_kept/phase_total)
            phase_fractions[str(phase_kept/phase_total)] += 1
            total, kept = total+phase_total, kept+phase_kept
            support |= {image(transport, x) for x in range(4) if mass[x]}
        assert support == layer["reach"][i], "mass support differs from the lift's reachable pairs"
        assert layer["children"][i] == support & layer["accepted"][i], "mass support misplaces the children"
        columns.append({"total": total, "kept": kept, "class": cycle["class"]})
    return columns, phase_fractions


def layer_record(layer, columns, phase_fractions):
    mass, kept = sum(c["total"] for c in columns), sum(c["kept"] for c in columns)
    by_class = defaultdict(lambda: [Fraction(0), Fraction(0)])
    for c in columns:
        by_class[c["class"]][0] += c["total"]
        by_class[c["class"]][1] += c["kept"]
    self_sufficient = sum(v[0] for k, v in by_class.items() if k in SELF_SUFFICIENT)
    longest = max(c["length"]*max(len(o) for o in orbits(c["monodromy"]) if any(y in o for ys in c["phases"].values() for y in ys))
                  for c in layer["cycles"])
    tc = [c["tc"] for c in layer["cycles"]]
    return {
        "layer": layer["depth"], "entry_type": layer["supply"], "old_survivors": len(columns),
        "mass_old": str(mass), "mass_new": str(kept),
        "mass_old_times_2^n": float(mass*2**layer["n"]), "kept_fraction": float(kept/mass),
        "self_sufficient_mass_fraction": float(self_sufficient/mass),
        "mass_fraction_by_class": {k: round(float(v[0]/mass), 4) for k, v in sorted(by_class.items())},
        "kept_fraction_by_class": {k: round(float(v[1]/v[0]), 4) for k, v in sorted(by_class.items())},
        "longest_new_orbit": longest, "first_star_period": layer["period"],
        "kept_fraction_per_old_phase_and_column": dict(sorted(phase_fractions.items())),
        "exploratory_cycle_parities": {"sum_t_mod_2": sum(t for t, _ in tc) % 2, "sum_c_mod_2": sum(c for _, c in tc) % 2,
                                       "cycles_by_tc": {f"{t}{c}": k for (t, c), k in sorted(Counter(tc).items())}},
    }


def census_masses(path):
    census = json.loads(path.read_text())["index15"]
    assert (census["a_count"], census["b_count"]) == tuple(1 << e for e in CENSUS_BOX)
    histogram = {int(k): v for k, v in census["histogram"].items()}
    total = sum(histogram.values())
    assert total == census["a_count"]*census["b_count"] and not census["censored_at_step_cap"]
    return {n: Fraction(sum(v for k, v in histogram.items() if k >= n), total) for n in range(max(histogram)+1)}


def read_schedule(path, config):
    rows = [line.split() for line in path.read_text().splitlines()]
    schedule = {int(d): {"period": int(p), "ratio": int(r), "type": t} for d, p, r, t in rows}
    assert list(schedule) == list(range(1, len(schedule)+1))
    reference = first_star_schedule(config, 24)
    assert all(schedule[d] == reference[d] for d in reference), "C++ schedule disagrees with first_star_schedule"
    return schedule


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--census", type=Path, default=HERE/"cap18-lifetime-census.json")
    parser.add_argument("--schedule", type=Path, default=HERE/SCHEDULE)
    parser.add_argument("--output", type=Path, default=HERE/"cap18-survivor-mass.json")
    args = parser.parse_args()
    census = census_masses(args.census)
    certified = {path: sha for name in CERTIFIED_SIDECARS
                 for path, sha in json.loads((HERE/name).read_text())["data_sha256"].items()}
    records, carried, config = {}, {}, None
    for name in RUNS:
        manifest = json.loads((HERE/name).read_text())
        config = manifest["config"]
        periods = [manifest["base"]["first_count"]]+[layer["first_count"] for layer in manifest["layers"]]
        for spec, old_period in zip(manifest["layers"], periods):
            layer = load(HERE, spec, old_period, config, certified)
            columns, phase_fractions = column_masses(layer)
            record = layer_record(layer, columns, phase_fractions)
            mass, kept = Fraction(record["mass_old"]), Fraction(record["mass_new"])
            n = layer["n"]
            if n in carried:
                assert carried[n] == mass, "a layer's kept mass differs from the next layer's old mass"
            carried[n+1] = kept
            if layer["supply"] in HALVING_LAYERS:
                assert kept*2 == mass
            assert layer["period"] <= 1 << CENSUS_BOX[0] and record["longest_new_orbit"] <= 1 << CENSUS_BOX[1]
            assert census[n] == mass and census[n+1] == kept, f"census disagrees with the lift at depth {n}"
            if layer["depth"] in records:
                assert records[layer["depth"]] == record, "the two runs disagree on a shared layer"
            records[layer["depth"]] = record
    unhalved = sum(k for r in records.values() if r["entry_type"] not in HALVING_LAYERS
                   for f, k in r["kept_fraction_per_old_phase_and_column"].items() if f != "1/2")
    assert unhalved, "control: no phase deviates from 1/2 anywhere, so the halving checks would be vacuous"
    schedule = read_schedule(args.schedule, config)
    halving = [d for d, s in schedule.items() if d >= 2 and s["type"] in HALVING_LAYERS]
    result = {
        "schema": "rule30.cap18-survivor-mass.v1",
        "source_sha256": {n: digest(HERE/n) for n in (
            Path(__file__).name, "first_star_schedule.cpp", "cap18_entry_supply.py",
            "cap18_four_sheet_propagation.py", "guarded_two_block_lift_statistics.py")},
        "inputs_sha256": {p.name: digest(p) for p in
                          [args.census, args.schedule]+[HERE/r for r in RUNS+CERTIFIED_SIDECARS]},
        "sidecars_match_sha256_recorded_in": list(CERTIFIED_SIDECARS),
        "validation": {
            "survivor_mass_lemma": "every old phase at every column of layers 5-16",
            "fixing_reflection_guard_line_quarters": "every old phase",
            "mass_support_equals_lift_reach_and_children": "every column",
            "consecutive_layers_agree": True,
            "control_phase_columns_not_halved_at_guard_line_and_point_layers": unhalved,
            "census_box_exact_through_depth": max(records),
            "census_equals_lift_mass_depths": [min(records)-1, max(records)],
            "schedule_matches_first_star_schedule_through": 24,
        },
        "mass_by_depth": {str(n): str(census[n]) for n in range(1, max(records)+1)},
        "mass_times_2^n_by_depth": {str(n): float(census[n]*2**n) for n in range(1, max(records)+1)},
        "first_star_schedule": {str(d): s for d, s in schedule.items()},
        "exact_halving_layers_from_schedule": halving,
        "exploratory_layers": [records[d] for d in sorted(records)],
        "scope": "Index 15 through depth 16 for the mass; the schedule is exact to its last layer. The lemma says "
                 "where the survivor mass must halve; it does not bound the mass below at guard-line or point layers "
                 "and decides neither uniform nor individual mortality.",
    }
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result["validation"], indent=1))
    for n in range(1, max(records)+1):
        print(n, result["mass_by_depth"][str(n)], "%.4f" % result["mass_times_2^n_by_depth"][str(n)])
    for r in result["exploratory_layers"]:
        print(r["layer"], r["entry_type"], "kept %.4f" % r["kept_fraction"], "ss %.3f" % r["self_sufficient_mass_fraction"],
              r["kept_fraction_by_class"])
    print("halving layers", halving)


if __name__ == "__main__":
    main()
