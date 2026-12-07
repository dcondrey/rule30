"""The self-sufficient share s_n past depth 15, and on the index 5 control.

Pre-registered in PREREGISTRATION-cap18-self-sufficient-share-depth19.md.

s_n is the share of the depth-n survivor mass carried by columns whose cycle monodromy is the central
translation z ("center") or a four-cycle ("rotation").  Those are exactly the classes whose every monodromy
orbit is closed under adding (1,0), so by the survivor-mass lemma of RESULTS-guarded-two-block-lift.md
section 9 they keep exactly half their mass at every layer type, giving mu_(n+1) >= s_n mu_n / 2.  Route
p1-cap18 turns on whether s_n can reach 0.

This is a thin companion to cap18_survivor_mass.py, not a second implementation: `load`, `column_masses`
and `layer_record` are imported from it unchanged, so the mass arithmetic, the survivor-mass-lemma
assertions and the class labels are that program's.  Two things it cannot do are the reason this file
exists:

1. it hard-codes the a < 2^11, b < 2^16 lifetime-census box and asserts every layer against it, which is
   exact only while P_n <= 2^11 (true through depth 16, false from 17);
2. it hard-codes the two index-15 runs and their index-15 certified sidecars.

Here the census cross-check is applied to exactly the layers where the box provably covers, and any run of
any family is accepted.  cap18_survivor_mass.py and cap18-survivor-mass.json are not touched, so no
recorded source_sha256 moves.

Regenerate the lifts (two_block_guarded_lift.cpp unmodified):

    c++ -O3 -std=c++17 two_block_guarded_lift.cpp -o guarded-lift
    ./guarded-lift --base-prefix capacity18-joint-15.data/depth-12 --base-depth 12 --max-depth 19 \\
        --prefix 213 --body1 13 --seam 1213 --body2 13 --suffix 03 --initial-tape 00 \\
        --max-states 120000000 --max-block-steps 4000000000 --seconds 7200 \\
        --output-prefix capacity18-guarded-19
    ./guarded-lift --base-prefix capacity18-joint-05.data/depth-12 --base-depth 12 --max-depth 24 \\
        --prefix 21213 --body1 13 --seam 031 --body2 31 --suffix 303 --initial-tape 00 \\
        --max-states 40000000 --max-block-steps 4000000000 --seconds 5400 \\
        --output-prefix capacity18-guarded-i05

then

    uv run python cap18_self_sufficient_share.py \\
        --run capacity18-guarded-19.json --run capacity18-guarded-i05.json \\
        --census-for capacity18-guarded-19.json
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
import json
from pathlib import Path
import time

import cap18_survivor_mass
from cap18_entry_supply import first_star_schedule
from cap18_survivor_mass import CENSUS_BOX, HALVING_LAYERS, SELF_SUFFICIENT, census_masses, column_masses, layer_record, load
from guarded_two_block_lift_statistics import digest

HERE = Path(__file__).resolve().parent

# PERF: `spread` calls `orbits` once per parameter phase per column; the index 5 control has over a million
# phases at its deepest layers. `orbits` is a pure function of one small integer, so memoising the name the
# imported module resolves is the same computation, and every caller treats the result as read-only.
cap18_survivor_mass.orbits = lru_cache(maxsize=None)(cap18_survivor_mass.orbits)


def covered_by_census(record):
    """The lifetime-census box a < 2^11, b < 2^16 measures this layer's mass exactly."""
    return record["first_star_period"] <= 1 << CENSUS_BOX[0] and record["longest_new_orbit"] <= 1 << CENSUS_BOX[1]


def run_records(manifest_path, certified, census):
    manifest = json.loads(manifest_path.read_text())
    config = manifest["config"]
    root = manifest_path.resolve().parent
    periods = [manifest["base"]["first_count"]]+[layer["first_count"] for layer in manifest["layers"]]
    schedule = first_star_schedule(config, depth=manifest["last_completed_depth"])
    records, carried, checked = {}, {}, {"census_layers": [], "halving_layers": []}
    for spec, old_period in zip(manifest["layers"], periods):
        assert spec["complete"], f"layer {spec['depth']} is incomplete"
        started = time.monotonic()
        layer = load(root, spec, old_period, config, certified)
        record = layer_record(layer, *column_masses(layer))
        assert record["entry_type"] == schedule[record["layer"]]["type"], "layer type disagrees with the schedule"
        assert record["first_star_period"] == spec["first_count"], "layer period is not the manifest's P_d"
        record["cycles_by_monodromy_class"] = dict(sorted(Counter(c["class"] for c in layer["cycles"]).items()))
        record["old_survivors_by_monodromy_class"] = dict(sorted(Counter(
            layer["cycles"][layer["cycle_of"][i]]["class"] for i in range(len(layer["old"]))).items()))
        record["seconds"] = round(time.monotonic()-started, 2)
        print(f"  layer {record['layer']:2d} {record['entry_type']:10s} |G_{layer['n']}|={record['old_survivors']:5d} "
              f"s_{layer['n']}={record['self_sufficient_mass_fraction']:.4f} "
              f"kept={record['kept_fraction']:.4f} ({record['seconds']}s)", flush=True)
        mass, kept, n = Fraction(record["mass_old"]), Fraction(record["mass_new"]), layer["n"]
        if n in carried:
            assert carried[n] == mass, "a layer's kept mass differs from the next layer's old mass"
        carried[n+1] = kept
        if record["entry_type"] in HALVING_LAYERS:
            assert kept*2 == mass, "the mass did not halve exactly at a z-pair or fibre layer"
            checked["halving_layers"].append(record["layer"])
        if census is not None and covered_by_census(record):
            assert census[n] == mass and census[n+1] == kept, f"census disagrees with the lift at depth {n}"
            checked["census_layers"].append(record["layer"])
        records[record["layer"]] = record
    return manifest, records, checked


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", type=Path, action="append", required=True, help="a two-block guarded lift manifest")
    parser.add_argument("--certified", type=Path, action="append", default=[],
                        help="a cap18_entry_supply.py artifact whose data_sha256 the run's sidecars must match")
    parser.add_argument("--census-for", type=Path, action="append", default=[],
                        help="runs whose family is the one cap18-lifetime-census.json enumerates (index 15)")
    parser.add_argument("--census", type=Path, default=HERE/"cap18-lifetime-census.json")
    parser.add_argument("--output", type=Path, default=HERE/"cap18-self-sufficient-share.json")
    args = parser.parse_args()

    certified = {path: sha for name in args.certified
                 for path, sha in json.loads(name.read_text())["data_sha256"].items()}
    census = census_masses(args.census)
    census_runs = {p.name for p in args.census_for}
    families = []
    for path in args.run:
        family_certified = dict(certified)
        manifest = json.loads(path.read_text())
        for spec in manifest["layers"]:
            for kind in ("routes", "cover", "entries"):
                name = spec["files"][kind]["path"]
                family_certified.setdefault(name, digest(path.resolve().parent/name))
        manifest, records, checked = run_records(path, family_certified,
                                                 census if path.name in census_runs else None)
        config = manifest["config"]
        depths = sorted(records)
        families.append({
            "manifest": path.name,
            "manifest_sha256": digest(path),
            "word": f"{config['prefix']}({config['body1']})^a{config['seam']}({config['body2']})^b{config['suffix']}",
            "initial_tape": config["initial_tape"],
            "base_depth": config["base_depth"],
            "last_completed_depth": manifest["last_completed_depth"],
            "stop_reason": manifest["stop_reason"],
            "uniform_family_mortality_proved": manifest["uniform_family_mortality_proved"],
            "sidecars_certified_against": [p.name for p in args.certified] or None,
            "checked": checked,
            "survivors_by_depth": {str(records[d]["layer"]-1): records[d]["old_survivors"] for d in depths}
                                  | {str(manifest["layers"][-1]["depth"]): manifest["layers"][-1]["survivors"]},
            "s_n": {str(records[d]["layer"]-1): round(records[d]["self_sufficient_mass_fraction"], 6) for d in depths},
            "kept_fraction": {str(d): round(records[d]["kept_fraction"], 6) for d in depths},
            "entry_type": {str(d): records[d]["entry_type"] for d in depths},
            "mass_times_2^n": {str(records[d]["layer"]-1): round(records[d]["mass_old_times_2^n"], 6) for d in depths},
            "mass_fraction_by_class": {str(records[d]["layer"]-1): records[d]["mass_fraction_by_class"] for d in depths},
            "cycles_by_monodromy_class": {str(records[d]["layer"]-1): records[d]["cycles_by_monodromy_class"]
                                          for d in depths},
            "old_survivors_by_monodromy_class": {str(records[d]["layer"]-1):
                                                 records[d]["old_survivors_by_monodromy_class"] for d in depths},
            "good_survivor_count": {str(records[d]["layer"]-1):
                                    sum(v for k, v in records[d]["old_survivors_by_monodromy_class"].items()
                                        if k in SELF_SUFFICIENT) for d in depths},
            "layers": [records[d] for d in depths],
        })

    result = {
        "schema": "rule30.cap18-self-sufficient-share.v1",
        "preregistration": "PREREGISTRATION-cap18-self-sufficient-share-depth19.md",
        "source_sha256": {n: digest(HERE/n) for n in (
            Path(__file__).name, "cap18_survivor_mass.py", "cap18_entry_supply.py",
            "cap18_four_sheet_propagation.py", "guarded_two_block_lift_statistics.py",
            "two_block_guarded_lift.cpp")},
        "definition": "s_n is the share of the depth-n survivor mass on columns whose cycle monodromy is the "
                      "central translation z or a four-cycle; it is layer_record's self_sufficient_mass_fraction "
                      "at depth n+1, so computing s_n needs the layer n+1 route table.",
        "validation": {
            "survivor_mass_lemma": "asserted by the imported column_masses on every old phase at every column "
                                   "of every layer listed here, including the index 5 control",
            "mass_support_equals_lift_reach_and_children": "every column",
            "consecutive_layers_agree": True,
            "exact_halving_asserted_at": {f["manifest"]: f["checked"]["halving_layers"] for f in families},
            "lifetime_census_agrees_at": {f["manifest"]: f["checked"]["census_layers"] for f in families},
            "layer_type_matches_first_star_schedule": "every layer",
        },
        "families": families,
        "scope": "Finite observations on the layers listed. A positive s_n at finitely many layers is not a "
                 "lower bound on s_n and decides neither uniform nor individual mortality. The index 5 rows "
                 "are the known-answer control: that family has a complete uniform mortality certificate.",
    }
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    for f in families:
        print(f"\n=== {f['manifest']}  {f['word']}  tape {f['initial_tape']}  "
              f"stop {f['stop_reason']}  mortality_proved {f['uniform_family_mortality_proved']}")
        print("  census-checked layers", f["checked"]["census_layers"], "| halving-checked", f["checked"]["halving_layers"])
        for r in f["layers"]:
            n = r["layer"]-1
            print(f"  n={n:2d} {r['entry_type']:10s} |G_n|={r['old_survivors']:5d} "
                  f"s_{n}={r['self_sufficient_mass_fraction']:.4f} kept={r['kept_fraction']:.4f} "
                  f"2^n mu_n={r['mass_old_times_2^n']:.4f} {r['mass_fraction_by_class']}")
    print("\nwrote", args.output)


if __name__ == "__main__":
    main()
