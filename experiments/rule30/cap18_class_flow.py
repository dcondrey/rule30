"""Mass flow between monodromy classes on the index-15 guarded lift, depths 4-15.

Exploratory, not pre-registered, and no claim. The survivor-mass lemma gives mu_(n+1) >= s_n mu_n/2,
where s_n is the share of the depth-n mass on z (center) and rotation columns, because those keep
exactly half at every layer type. Uniform mortality therefore needs s_n = 0 at some layer. This asks
how the surviving mass reaches those columns: which parent classes send mass to a center or rotation
child, and how much. Broad replenishment means vacating the self-sufficient classes needs many
independent failures at once; narrow replenishment means it needs one.

The ambient two-layer algebra of cap18-four-sheet-propagation.json already shows every parent class
except a four-traversal rotation at odd word length *can* have a center or rotation child. That is
possibility over all 8192 states with arbitrary incoming constants. This measures what the guard
actually keeps.

Reads the same lifts and sidecars as cap18_survivor_mass.py; its docstring regenerates them.

    uv run --offline --no-project --with numpy python cap18_class_flow.py
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path

from cap18_entry_supply import LIFTED_CLASSES
from cap18_survivor_mass import CERTIFIED_SIDECARS, RUNS, SELF_SUFFICIENT, load, spread
from guarded_two_block_lift_statistics import digest, image

HERE = Path(__file__).resolve().parent
CLASSES = ("center", "rotation", "fixing_reflection", "free_reflection", "identity")


def outflow(layer):
    """Per old column: its class, and the kept mass on each accepted pair, keyed by the child column."""
    n = layer["n"]
    columns = []
    for i, q in enumerate(layer["old"]):
        cycle = layer["cycles"][layer["cycle_of"][i]]
        transport = cycle["transport"][layer["position"][i]]
        weight = Fraction(1, layer["period"]*cycle["length"])
        by_pair = [Fraction(0)]*4
        for pairs in cycle["phases"].values():
            for x, m in enumerate(spread(pairs, cycle["monodromy"], weight)):
                by_pair[image(transport, x)] += m
        kept = {int(q) | (y << (2*n+1)): by_pair[y] for y in layer["accepted"][i] if by_pair[y]}
        columns.append({"class": cycle["class"], "total": sum(by_pair), "kept": kept})
    return columns


def flow_record(depth, parents, children, child_columns):
    """Mass from each parent class at depth-1 onto each child class at depth."""
    index = {int(q): i for i, q in enumerate(children["old"])}
    classes = [children["cycles"][children["cycle_of"][i]]["class"] for i in range(len(children["old"]))]
    matrix = defaultdict(lambda: defaultdict(Fraction))
    kept_by_class, unmatched = defaultdict(Fraction), Fraction(0)
    for column in parents:
        for child, mass in column["kept"].items():
            kept_by_class[column["class"]] += mass
            if child in index:
                matrix[column["class"]][classes[index[child]]] += mass
            else:
                unmatched += mass
    assert unmatched == 0, "a surviving child column is absent from the next layer's saved columns"
    for parent, allowed in LIFTED_CLASSES.items():
        assert set(matrix.get(parent, {})) <= set(allowed), \
            f"control: {parent} children at depth {depth} fall outside the proved section 7 lift lemma"
    total_kept = sum(kept_by_class.values())
    into_self = {c: sum(m for k, m in row.items() if k in SELF_SUFFICIENT) for c, row in matrix.items()}
    feeders = sorted(c for c, m in into_self.items() if m)
    self_mass = sum(into_self.values())
    direct = sum(c["total"] for c in child_columns if c["class"] in SELF_SUFFICIENT)
    assert self_mass == direct and total_kept == sum(c["total"] for c in child_columns), \
        f"the flow into depth {depth} disagrees with that depth's own column masses"
    return {
        "depth": depth-1, "child_depth": depth,
        "mass_into_self_sufficient": str(self_mass),
        "share_of_kept_mass_into_self_sufficient": float(self_mass/total_kept) if total_kept else 0.0,
        "parent_classes_feeding_self_sufficient": feeders,
        "parent_classes_present": sorted(kept_by_class),
        "share_by_parent_class": {c: round(float(into_self[c]/kept_by_class[c]), 4)
                                  for c in sorted(kept_by_class) if kept_by_class[c]},
        "largest_single_feeder_share": round(float(max(into_self.values())/self_mass), 4) if self_mass else None,
        "weakest_class_share": round(min(float(into_self[c]/kept_by_class[c])
                                         for c in kept_by_class if kept_by_class[c]), 4),
        "matrix": {c: {k: round(float(m/kept_by_class[c]), 4) for k, m in sorted(row.items())}
                   for c, row in sorted(matrix.items())},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--output", type=Path, default=HERE/"cap18-class-flow.json")
    args = parser.parse_args()
    certified = {path: sha for name in CERTIFIED_SIDECARS
                 for path, sha in json.loads((HERE/name).read_text())["data_sha256"].items()}
    layers, config = {}, None
    for name in RUNS:
        manifest = json.loads((HERE/name).read_text())
        config = manifest["config"]
        periods = [manifest["base"]["first_count"]]+[layer["first_count"] for layer in manifest["layers"]]
        for spec, old_period in zip(manifest["layers"], periods):
            if spec["depth"] not in layers:
                layers[spec["depth"]] = load(HERE, spec, old_period, config, certified)
    columns = {depth: outflow(layer) for depth, layer in layers.items()}
    flows = []
    for depth in sorted(layers):
        if depth+1 in layers:
            flows.append(flow_record(depth, columns[depth], layers[depth+1], columns[depth+1]))
    every_layer_feeders = sorted({c for f in flows for c in f["parent_classes_feeding_self_sufficient"]})
    minimum_feeders = min(len(f["parent_classes_feeding_self_sufficient"]) for f in flows)
    result = {
        "schema": "rule30.cap18-class-flow.v1",
        "status": "exploratory_not_preregistered_no_claim",
        "source_sha256": {n: digest(HERE/n) for n in (Path(__file__).name, "cap18_survivor_mass.py",
                                                      "cap18_entry_supply.py")},
        "inputs_sha256": {n: digest(HERE/n) for n in RUNS+CERTIFIED_SIDECARS},
        "summary": {
            "depths": [flows[0]["depth"], flows[-1]["depth"]],
            "classes_that_ever_feed_self_sufficient": every_layer_feeders,
            "fewest_feeding_classes_at_any_depth": minimum_feeders,
            "share_into_self_sufficient_range": [min(f["share_of_kept_mass_into_self_sufficient"] for f in flows),
                                                 max(f["share_of_kept_mass_into_self_sufficient"] for f in flows)],
            "largest_single_feeder_share_range": [min(f["largest_single_feeder_share"] for f in flows),
                                                 max(f["largest_single_feeder_share"] for f in flows)],
            "feeding_of_present_classes_by_depth": {str(f["depth"]): [len(f["parent_classes_feeding_self_sufficient"]),
                                                                      len(f["parent_classes_present"])] for f in flows},
            "weakest_class_share_by_depth": {str(f["depth"]): f["weakest_class_share"] for f in flows},
            "control_children_of_center_and_rotation_inside_section_7_lemma": True,
            "control_flow_equals_next_depth_column_masses": True,
        },
        "flows": flows,
        "scope": "Index 15, depths 4-15, guarded survivors only. A mass share here is of the kept mass at that "
                 "depth, so it is what the guard actually passed, not what the two-layer algebra permits. "
                 "Nothing here bounds any depth past 15.",
    }
    args.output.write_text(json.dumps(result, indent=1)+"\n")
    print(json.dumps(result["summary"], indent=1))
    for f in flows:
        print(f"depth {f['depth']:>2} -> {f['child_depth']:>2}  into self-sufficient "
              f"{f['share_of_kept_mass_into_self_sufficient']:.4f}  from {len(f['parent_classes_feeding_self_sufficient'])}"
              f" of {len(f['parent_classes_present'])} classes  largest feeder {f['largest_single_feeder_share']}")


if __name__ == "__main__":
    main()
