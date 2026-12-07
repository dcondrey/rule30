"""The guard-independent SAFE count on every saved guarded lift, and the lemma checks off index 15.

Pre-registered in PREREGISTRATION-cap18-safe-set-and-seam-23.md.

A depth-n column dies at layer n+1 exactly when its reachable set R misses its accepted set A, and
the balanced guard lemma makes A one of the four guard lines. Those four are the AG(2,2) lines in
directions (0,1) and (1,1); the two lines in direction (1,0), {0,2} and {1,3}, are never accepted
sets. So a column whose R lies in NO guard line survives whatever its A turns out to be:

    SAFE_n = #{q in G_n : R(q) is in no guard line} = #{q : |R(q)| >= 3 or R(q) in {{0,2},{1,3}}}

and SAFE_n > 0 forces G_(n+1) nonempty. A z-pair is exactly {0,2} or {1,3}, and corollary 3 of the
entry-supply lemma closes a z or four-cycle cycle's entry set to one containing a z-pair, so the
GOOD set (columns on a z or rotation cycle) is contained in SAFE. SAFE is therefore a strictly
weaker sufficient condition than the one route p1-cap18 tracks, with the same consequence.

This is a thin companion to cap18_entry_supply.py, not a second implementation: `load_layer`,
`lift_lemma` and `first_star_schedule` are imported from it unchanged, so the balanced-guard and
lift-lemma assertions and the reach sets are that program's. It exists because that program's
main() is index-15 specific in three places -- it asserts stop_reason depth_cap, compares against
the committed index-15 run, and reads the index-15 exhaustive closures -- so it refuses any other
family and both closed controls. Nothing it imports is edited and no recorded source_sha256 moves.

    uv run python cap18_safe_set.py --run capacity18-guarded-19.json --run capacity18-guarded-i05b4.json \\
        --run capacity18-guarded-i27.json --run capacity18-guarded-i08.json \\
        --run capacity18-guarded-i23.json --run capacity18-guarded-i34.json
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from cap18_entry_supply import GUARD_LINES, check_corollaries, first_star_schedule, lift_lemma, load_layer
from cap18_survivor_mass import SELF_SUFFICIENT
from guarded_two_block_lift_statistics import digest

HERE = Path(__file__).resolve().parent
Z_PAIRS = (frozenset({0, 2}), frozenset({1, 3}))


def safe(reach):
    """True when this column's reachable set lies in no guard line, so no accepted set can miss it."""
    pairs = frozenset(reach)
    assert pairs, "a surviving column with an empty reachable set"
    return not any(pairs <= line for line in GUARD_LINES)


def family(path):
    manifest = json.loads(path.read_text())
    config = manifest["config"]
    root = path.resolve().parent
    periods = [manifest["base"]["first_count"]]+[spec["first_count"] for spec in manifest["layers"]]
    schedule = first_star_schedule(config, depth=manifest["last_completed_depth"])
    layers = [load_layer(root, spec, old_period, config)
              for spec, old_period in zip(manifest["layers"], periods)]
    rows, violations = [], 0
    for spec, layer in zip(manifest["layers"], layers):
        assert spec["complete"], f"layer {spec['depth']} is incomplete"
        entry = schedule[layer["depth"]]
        assert (entry["period"], entry["ratio"], entry["type"]) == \
            (spec["first_count"], layer["orbit_size"], layer["supply"]), "schedule disagrees with the lift"
        classes = list(layer["class_of"])
        n = layer["depth"]-1
        good = sum(c in SELF_SUFFICIENT for c in classes)
        safe_count = sum(safe(r) for r in layer["reach"])
        z_pair_only = sum(frozenset(r) in Z_PAIRS for r in layer["reach"])
        deaths = check_corollaries(layer)
        rows.append({
            "n": n, "entry_type": layer["supply"], "G_n": len(layer["old_states"]),
            "SAFE_n": safe_count, "GOOD_n": good,
            "safe_over_good": round(safe_count/good, 4) if good else None,
            "safe_by_z_pair_alone": z_pair_only,
            "reachable_size_histogram": {str(k): v for k, v in sorted(Counter(map(len, layer["reach"])).items())},
            "survivors_by_monodromy_class": dict(sorted(Counter(classes).items())),
            "deaths_by_monodromy_class": deaths,
            "children": int(layer["live"].sum()),
        })
        assert not any(k in SELF_SUFFICIENT for k in deaths), "a survivor on a z or rotation cycle died"
        assert safe_count <= len(layer["old_states"])
        assert good <= safe_count, "the GOOD set is not inside the SAFE set; the containment argument is wrong"
    for parent, child in zip(layers, layers[1:]):
        violations += lift_lemma(parent, child)["violations"]
    return {
        "manifest": path.name, "manifest_sha256": digest(path),
        "word": f"{config['prefix']}({config['body1']})^a{config['seam']}({config['body2']})^b{config['suffix']}",
        "initial_tape": config["initial_tape"], "body1_equals_body2": config["body1"] == config["body2"],
        "base_depth": config["base_depth"], "last_completed_depth": manifest["last_completed_depth"],
        "stop_reason": manifest["stop_reason"],
        "uniform_family_mortality_proved": manifest["uniform_family_mortality_proved"],
        "lift_lemma_violations": violations,
        "last_layer_survivors": manifest["layers"][-1]["survivors"],
        "layers": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--run", type=Path, action="append", required=True)
    parser.add_argument("--output", type=Path, default=HERE/"cap18-safe-set.json")
    args = parser.parse_args()
    families = [family(p) for p in args.run]
    result = {
        "schema": "rule30.cap18-safe-set.v1",
        "preregistration": "PREREGISTRATION-cap18-safe-set-and-seam-23.md",
        "source_sha256": {n: digest(HERE/n) for n in (
            Path(__file__).name, "cap18_entry_supply.py", "cap18_survivor_mass.py",
            "cap18_four_sheet_propagation.py", "guarded_two_block_lift_statistics.py",
            "two_block_guarded_lift.cpp")},
        "definition": "SAFE_n counts the depth-n columns whose reachable set lies in no guard line, so no "
                      "accepted set can miss it and the column has a child whatever its guard turns out to be. "
                      "It contains the GOOD set (columns on a z or four-cycle cycle), asserted here at every "
                      "layer of every family, and SAFE_n > 0 forces G_(n+1) nonempty.",
        "validation": {
            "balanced_guard_lemma": "every column's accepted set is a guard line, asserted by the imported "
                                    "load_layer on every layer listed here",
            "layer_type_matches_first_star_schedule": "every layer",
            "no_death_on_z_or_rotation_cycles": "every layer",
            "good_inside_safe": "every layer",
            "lift_lemma_violations": {f["manifest"]: f["lift_lemma_violations"] for f in families},
        },
        "families": families,
        "scope": "Finite observations on the layers listed. SAFE_n positive at finitely many layers bounds "
                 "nothing and decides neither uniform nor individual mortality; what it can settle is whether "
                 "SAFE is correctly derived and how much larger than GOOD it is.",
    }
    args.output.write_text(json.dumps(result, indent=2)+"\n")
    for f in families:
        print(f"\n=== {f['manifest']}  {f['word']}  body1==body2 {f['body1_equals_body2']}  "
              f"stop {f['stop_reason']}  mortality_proved {f['uniform_family_mortality_proved']}  "
              f"lift_lemma_violations {f['lift_lemma_violations']}")
        for r in f["layers"]:
            print(f"  n={r['n']:2d} {r['entry_type']:10s} |G_n|={r['G_n']:5d} SAFE={r['SAFE_n']:5d} "
                  f"GOOD={r['GOOD_n']:5d} ratio={r['safe_over_good']} zpair_only={r['safe_by_z_pair_alone']:4d} "
                  f"|R| {r['reachable_size_histogram']} deaths {r['deaths_by_monodromy_class']}")
        print(f"  last layer survivors {f['last_layer_survivors']}")
    print("\nwrote", args.output)


if __name__ == "__main__":
    main()
