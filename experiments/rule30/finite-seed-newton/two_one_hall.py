"""Decide the registered two-one Hall class using the existing stop certificate."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from support_stop_cylinders import audit_witness
from unit_deletion_signature import independent
from zero_suffix import DRIVE, Stop, children


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "initial-bit-certificate.json"


def audit() -> dict:
    certificate = json.loads(CERTIFICATE.read_text())
    previous = json.loads((HERE / "support-stop-cylinders-verification.json").read_text())
    assert certificate["drive"] == list(DRIVE)
    assert previous["certificate_sha256"] == hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest()
    expected = {2}
    levels = []
    failures = []
    for depth, encoded in enumerate(certificate["levels"][:2], 1):
        witnesses = tuple(Stop(int(row["seed"]), row["kind"], row["block"], row["prefix_width"])
                          for row in encoded)
        assert {w.seed for w in witnesses} == expected
        assert len(witnesses) == len(expected)
        assert all(w.seed.bit_count() == depth for w in witnesses)
        saved = {int(case["seed"]): case for case in previous["levels"][depth - 1]["cases"]}
        records = []
        for witness in witnesses:
            record = audit_witness(witness)
            assert record == saved[witness.seed]
            units = [k for k in record["unit_indices"]
                     if k + 1 < witness.block or witness.kind == "rise"]
            assert len(units) <= 1
            probes = []
            if units and units[0] >= 3:
                source = units[0]
                for bit in range(witness.seed.bit_length()):
                    if witness.seed >> bit & 1:
                        states = independent(witness.seed ^ (1 << bit), source + 1)
                        change = states[source + 1][0] - states[source][0]
                        probes.append({"removed_bit": bit, "unit_change": change,
                                       "neighbor": change != 1,
                                       "states": [[d, str(c)] for d, c in states]})
                assert len(probes) == depth
                if not any(probe["neighbor"] for probe in probes):
                    failures.append({"seed": witness.seed, "unit_source": source,
                                     "deletions": probes, "physical_stop": record})
            records.append({"seed": witness.seed, "physical_stop": record,
                            "admissible_units": units,
                            "matching_reason": "empty" if not units else
                                               "section119" if units[0] <= 2 else
                                               "independent_deletions",
                            "deletions": probes})
        levels.append({"initial_ones": depth, "nodes": len(records), "cases": records})
        expected = {child for w in witnesses for child in children(w)}
    assert [level["nodes"] for level in levels] == [1, 20]
    root = levels[0]["cases"][0]
    assert root["admissible_units"] == []
    return {"substance": "certified finite computation; arbitrary-gap coverage proved in RESULTS.md",
            "certificate_sha256": previous["certificate_sha256"],
            "root_guard": root["physical_stop"]["initial_guard"],
            "levels": levels, "hall_failures": sorted(failures, key=lambda case: case["seed"])}


if __name__ == "__main__":
    result = audit()
    (HERE / "two-one-hall-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"levels": [{"initial_ones": level["initial_ones"], "nodes": level["nodes"],
                                  "unit_cases": [{"seed": case["seed"], "units": case["admissible_units"],
                                                  "matching_reason": case["matching_reason"],
                                                  "neighbor_bits": [probe["removed_bit"]
                                                                    for probe in case["deletions"]
                                                                    if probe["neighbor"]]}
                                                 for case in level["cases"] if case["admissible_units"]]}
                                 for level in result["levels"]],
                      "root_guard": result["root_guard"], "hall_failures": result["hall_failures"]}), flush=True)
