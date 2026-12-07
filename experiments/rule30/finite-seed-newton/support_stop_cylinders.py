"""Certify original-support payment on existing physical-stop cylinders."""

from __future__ import annotations

from dataclasses import asdict
import hashlib
import json
from pathlib import Path

from defect_rank import core_step, normalize
from survivors import macro
from verify import numbered_rows
from zero_suffix import DRIVE, Stop, cap_prefix_width, children, stopping_witness


HERE = Path(__file__).resolve().parent
CERTIFICATE = HERE / "initial-bit-certificate.json"


def first_difference(row: int) -> int:
    layers, core = normalize(row)
    different = (core ^ 2) & 127
    assert different
    return 7 * layers + (different & -different).bit_length()


def physical_history(seed: int, blocks: int) -> tuple[int, ...]:
    numbered = tuple(sum(bit << j for j, bit in enumerate(cells))
                     for time, cells in enumerate(numbered_rows(seed, 4 * blocks, DRIVE))
                     if time % 4 == 0)
    row = seed
    for k, actual in enumerate(numbered):
        assert actual == row
        if k < blocks:
            row = macro(row)
    return numbered


def audit_witness(witness: Stop) -> dict:
    seed, stop = witness.seed, witness.block
    rows = physical_history(seed, stop)
    states = tuple(normalize(row) for row in rows)
    assert seed & 3 == 2
    for k, row in enumerate(rows):
        if k < stop:
            assert row & 1 == 0 and cap_prefix_width(row) is None
            delta, after = core_step(states[k][1])
            assert (states[k][0] + delta, after) == states[k + 1]
        elif witness.kind == "rise":
            assert row & 1 and witness.prefix_width == 1
        else:
            assert witness.kind == "cap" and row & 1 == 0
            assert cap_prefix_width(row) == witness.prefix_width
    final_first = first_difference(rows[-1])
    assert final_first <= witness.prefix_width
    for k, row in enumerate(rows):
        assert first_difference(row) <= final_first + 4 * (stop - k)
    units = [k for k in range(stop) if states[k + 1][0] - states[k][0] == 1]
    bound = witness.cone_width
    forced = (seed & ((1 << bound) - 1)).bit_count()
    return {"seed": str(seed), "stop_kind": witness.kind, "stop": stop,
            "explicit_stop_width": witness.prefix_width, "initial_guard": bound,
            "forced_initial_ones": forced, "units_through_stop": len(units),
            "unit_indices": units, "charge_inequality": len(units) <= forced,
            "final_first_difference": final_first}


def audit() -> dict:
    phase = (0, 1, 0, 0, 0, 0, 0)
    phases = []
    for wall in DRIVE:
        phases.append(list(phase))
        assert phase[-1] == wall
        phase = tuple(phase[(j - 1) % 7] ^ (phase[j] | phase[(j + 1) % 7])
                      for j in range(7))
    assert phase == (0, 1, 0, 0, 0, 0, 0)
    certificate = json.loads(CERTIFICATE.read_text())
    assert certificate["drive"] == list(DRIVE)
    expected = {2}
    levels = []
    failures = []
    for depth, encoded in enumerate(certificate["levels"], 1):
        witnesses = tuple(Stop(int(row["seed"]), row["kind"], row["block"], row["prefix_width"])
                          for row in encoded)
        assert len(witnesses) == len({w.seed for w in witnesses})
        assert {w.seed for w in witnesses} == expected
        assert all(w.seed.bit_count() == depth for w in witnesses)
        records = [audit_witness(w) for w in witnesses]
        failures.extend(row for row in records if not row["charge_inequality"])
        levels.append({"initial_ones": depth, "nodes": len(records),
                       "maximum_units_through_stop": max(row["units_through_stop"] for row in records),
                       "maximum_stop": max(row["stop"] for row in records),
                       "maximum_initial_guard": max(row["initial_guard"] for row in records),
                       "cases": records})
        expected = {child for w in witnesses for child in children(w)}
    assert [level["nodes"] for level in levels] == [1, 20, 363, 5801]
    switches = []
    for seed in (130, 1154, 18907394, 4454, 3814):
        witness = stopping_witness(seed, 96)
        record = audit_witness(witness)
        original = physical_history(seed, witness.block)
        counts = tuple(normalize(row)[0] for row in original)
        base = seed & ((1 << witness.cone_width) - 1)
        for tail in (1, 85):
            extended = base | (tail << witness.cone_width)
            after = physical_history(extended, witness.block)
            assert tuple(normalize(row)[0] for row in after) == counts
            mask = (1 << witness.prefix_width) - 1
            assert after[-1] & mask == original[-1] & mask
        if seed in (1154, 18907394):
            assert [[counts[k], counts[k + 1]] for k in (6, 21)] == [[counts[6], counts[7]]] * 2
            record["repeated_intervals"] = [[counts[k], counts[k + 1]] for k in (6, 21)]
        record["stop_witness"] = asdict(witness)
        switches.append(record)
    return {"substance": "certified finite computation; cylinder implication proved in RESULTS.md",
            "relay_phases": phases, "levels": levels, "failed_cylinder_inequalities": failures,
            "switches": switches,
            "certificate_sha256": hashlib.sha256(CERTIFICATE.read_bytes()).hexdigest()}


if __name__ == "__main__":
    result = audit()
    (HERE / "support-stop-cylinders-verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"levels": [{key: value for key, value in level.items() if key != "cases"}
                                  for level in result["levels"]],
                      "failed_cylinder_inequalities": result["failed_cylinder_inequalities"],
                      "switches": result["switches"]}), flush=True)
