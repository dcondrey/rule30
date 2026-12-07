"""Audit coverage of capacity-18 certificates without treating caps as proofs.

This checks proof-artifact identities and complete language coverage. The
linked independent finite-state/row verifiers check the mathematical closure
certificates themselves; their source and input hashes must remain current.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while chunk := handle.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def source_hashes(record, unused=()):
    for name, expected in record.get("source_sha256", record.get("sources", {})).items():
        if name in unused:
            continue
        path = Path(name)
        if not path.is_absolute():
            path = HERE / path
        assert sha(path) == expected, ("stale source", str(path))


def main():
    language_path = HERE / "capacity18-language-audit.json"
    simple_path = HERE / "capacity18-simple-families.json"
    language = json.loads(language_path.read_text())
    simple = json.loads(simple_path.read_text())
    source_hashes(language)
    source_hashes(simple)
    assert language["capacity_cap"] == simple["capacity"] == 18
    assert language["number_of_patterns"] == 32
    assert language["verification"]["all_lengths"]
    new = {p["cap32_pattern_index"]: p for p in language["new_capacity18_patterns"]}
    assert len(new) == 19
    proofs, unresolved = [], []
    dependencies = [language_path, simple_path]
    for item in simple["family_proofs"]:
        i = item["cap32_pattern_index"]
        assert item["pattern"] == new[i]
        assert item["uniform_family_mortality_proved"]
        if "independent" in item:
            independent = item["independent"]
            assert independent["uniform_family_mortality_verified"]
            source_hashes(independent)
        if "primary_certificate" in item:
            primary_path = HERE / item["primary_certificate"]
            primary = json.loads(primary_path.read_text())
            assert primary["uniform_family_mortality_proved"]
            source_hashes(primary)
            dependencies.append(primary_path)
        proofs.append({"cap32_pattern_index": i, "kind": item["kind"],
                       "N_max": item["N_max"], "D_max": item["D_max"]})
    assert len(proofs) == 12
    for i in sorted(set(new) - {p["cap32_pattern_index"] for p in proofs}):
        path = HERE / f"capacity18-joint-{i:02d}.json"
        joint = json.loads(path.read_text())
        # The early capped attempts never executed the independent checker;
        # their snapshot of that then-developing file is not proof provenance.
        source_hashes(joint, unused=() if joint["uniform_family_mortality_proved"]
                      else ("verify_two_block_family.py",))
        dependencies.append(path)
        pattern = new[i]
        parts = pattern["parts"]
        a, b = [j for j, x in enumerate(parts) if isinstance(x, dict)]
        family = joint["family"]
        assert (family["prefix"], family["body1"], family["seam"], family["body2"], family["suffix"], family["initial_tape"]) == (
            "".join(parts[:a]), parts[a]["repeat"], "".join(parts[a+1:b]),
            parts[b]["repeat"], "".join(parts[b+1:]) + pattern["birth_suffix"], pattern["scalars"])
        if not joint["uniform_family_mortality_proved"]:
            closed = [r for r in joint["trials"] if r["complete"]]
            last = closed[-1] if closed else None
            unresolved.append({"cap32_pattern_index": i,
                               "last_closed_depth": last["depth"] if last else None,
                               "last_closed_survivors": last["evaluation"]["survivors"] if last else None,
                               "final_stop_reason": joint["trials"][-1]["stop_reason"],
                               "uniform_mortality_proved": False})
            continue
        independent = joint["independent"]
        assert independent["uniform_family_mortality_verified"]
        source_hashes(independent)
        primary_path = HERE / joint["final_primary"]
        primary = json.loads(primary_path.read_text())
        source_hashes(primary)
        assert primary["complete"] and primary["uniform_family_mortality_proved"]
        assert primary["joint"]["closed"] and primary["joint"]["all_seeds_included"]
        assert primary["evaluation"]["states_checked"] == primary["joint"]["states"]
        assert primary["evaluation"]["survivors"] == 0
        for key, expected in primary["data_sha256"].items():
            assert sha(primary_path.parent / primary["files"][key]["path"]) == expected
        proofs.append({"cap32_pattern_index": i, "kind": "joint_two_star",
                       "N_max": independent["max_original_successful_updates"],
                       "D_max": independent["max_original_repeats"],
                       "certificate": path.name, "independent_checker": "verify_two_block_family.py"})
    assert {p["cap32_pattern_index"] for p in proofs + unresolved} == set(new)
    # This continuation verifies all parameter pairs at three more temporal
    # depths, but its surviving final layer must not upgrade pattern15.
    lift_path = HERE / "capacity18-guarded-15.json"
    lift_check_path = HERE / "capacity18-guarded-15-independent.json"
    lift = json.loads(lift_path.read_text())
    lift_check = json.loads(lift_check_path.read_text())
    source_hashes(lift_check)
    assert lift_check["all_saved_layers_verified"]
    assert not lift_check["uniform_family_mortality_verified"]
    assert not lift["uniform_family_mortality_proved"]
    assert lift_check["last_completed_depth"] == lift["last_completed_depth"] == 15
    assert lift_check["remaining_surviving_columns"] == 545
    assert lift_check["producer_stop_reason"] == lift["stop_reason"] == "route_cache_state_cap"
    assert len(lift["layers"]) == len(lift_check["layers"]) == 3
    for primary_layer, checked_layer in zip(lift["layers"], lift_check["layers"]):
        assert primary_layer["depth"] == checked_layer["depth"]
        assert primary_layer["complete"]
        assert primary_layer["survivors"] == checked_layer["survivors"]
        for key, expected in checked_layer["data_sha256"].items():
            assert sha(lift_path.parent / primary_layer["files"][key]["path"]) == expected
    entry = next(p for p in unresolved if p["cap32_pattern_index"] == 15)
    entry["guarded_lift"] = {
        "certificate": lift_path.name, "independent": lift_check_path.name,
        "last_verified_depth": 15, "remaining_surviving_columns": 545,
        "uniform_mortality_proved": False,
    }
    dependencies.extend((lift_path, lift_check_path))
    result = {
        "schema": "rule30.capacity18-mortality-coverage.v1",
        "capacity": 18, "new_patterns": 19,
        "proved_new_patterns": sorted(proofs, key=lambda p: p["cap32_pattern_index"]),
        "unresolved_new_patterns": unresolved,
        "new_patterns_proved": len(proofs),
        "uniform_capacity18_mortality_proved": not unresolved,
        "max_N_over_completed_patterns_only": max(p["N_max"] for p in proofs),
        "max_D_over_completed_patterns_only": max(p["D_max"] for p in proofs),
        "source_sha256": {str(p.relative_to(HERE)): sha(p) for p in [Path(__file__), *dependencies]},
        "scope": "Coverage and current provenance of the linked exact certificates. No bound is asserted for any unresolved family or for all capacity18 when this artifact lists unresolved patterns.",
    }
    target = HERE / "capacity18-mortality-audit.json"
    target.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"proved_new_patterns": len(proofs),
                      "unresolved_indices": [p["cap32_pattern_index"] for p in unresolved],
                      "uniform_capacity18_mortality_proved": not unresolved,
                      "completed_only_N_max": result["max_N_over_completed_patterns_only"],
                      "completed_only_D_max": result["max_D_over_completed_patterns_only"]}))


if __name__ == "__main__":
    main()
