"""Audit value-separated repeat charges using local algebra and saved tapes.

No trajectory, spatial orbit, original census, or new history count is computed.
The unrestricted I>=D00 and H>=D11 assertions remain conjectures.  The
stronger replacement of the complete H by a two-step fiber capacity is tested
and refuted using already certified residue tapes.
"""
from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE / "repeat-value-budget-audit.json"
SOURCES = (HERE / "bounded-capacity-language.json",
           HERE / "merger-capacity-obstruction.json")


def terminal_toggle_table():
    rows = []
    for u, v, p, a, b in product((0, 1), repeat=5):
        vv = v ^ (p | b)
        uu = u ^ (vv | a)
        toggled_u = u ^ (vv | (a ^ 1))
        assert toggled_u == uu ^ (1 ^ vv)
        rows.append({"incoming": [u, v, p], "input": 2*a+b,
                     "output": 2*uu+vv,
                     "toggled_output": 2*toggled_u+vv,
                     "guard_scalar": uu if uu == vv else None,
                     "toggled_guard_scalar": toggled_u if toggled_u == vv else None})
    assert len(rows) == 32
    for row in rows:
        if row["output"] & 1:
            assert row["output"] == row["toggled_output"]
        else:
            assert row["output"] ^ row["toggled_output"] == 2
        if row["guard_scalar"] == 0:
            assert row["toggled_guard_scalar"] is None
        if row["guard_scalar"] == 1:
            assert row["toggled_guard_scalar"] == 1
    return rows


def repeat_counts(tape):
    return (sum(a == b == "0" for a, b in zip(tape, tape[1:])),
            sum(a == b == "1" for a, b in zip(tape, tape[1:])))


def record(family, row, residue, tape, capacity, **extra):
    d00, d11 = repeat_counts(tape)
    return {"family": family, "row": row, "residue": residue,
            "tape": tape, "D00": d00, "D11": d11,
            "D": d00+d11, "Q2_min_over_residue": capacity,
            "required_2_to_D11": 1 << d11,
            "restricted_Q2_bound_holds": capacity >= 1 << d11,
            **extra}


def main():
    bounded, merger = [json.loads(p.read_text()) for p in SOURCES]
    records = []
    for family in ("closed_303_family", "unresolved_21213_family"):
        for row in bounded[family]["rows"]:
            for residue, suffix in row["accepted_residues"].items():
                residue = int(residue)
                # The 303 family has Q2=2 at k=0, Q2=6 at every k>=1.
                # A residue zero includes that singleton; use its minimum.
                capacity = 2 if family == "closed_303_family" and residue == 0 else 6
                records.append(record(family, row["further_updates"], residue,
                                      "00"+suffix, capacity,
                                      spatial_period=row["spatial_period_in_13_blocks"],
                                      original_length_at_residue=(3 if family == "closed_303_family" else 5)+2*residue))
    for row in merger["complete_spatial_orbit_certificate"]:
        for residue, tape in row["accepted_gap_residues"].items():
            records.append(record("constant_108_family", row["successful_steps"],
                                  int(residue), tape, 108,
                                  spatial_period=row["spatial_period"],
                                  original_length_at_residue=10+int(residue)))
    summaries = []
    for family in ("closed_303_family", "unresolved_21213_family", "constant_108_family"):
        rows = [r for r in records if r["family"] == family]
        failures = [r for r in rows if not r["restricted_Q2_bound_holds"]]
        summaries.append({"family": family, "cached_residue_records": len(rows),
                          "max_D00": max(r["D00"] for r in rows),
                          "max_D11": max(r["D11"] for r in rows),
                          "failures": len(failures),
                          "first_failure": min(failures, key=lambda r: (len(r["tape"]),r["residue"])) if failures else None})
    failures = [r for r in records if not r["restricted_Q2_bound_holds"]]
    assert failures, "The saved tapes are expected to refute the restricted proposal."
    first = min(failures, key=lambda r: (len(r["tape"]),r["original_length_at_residue"]))
    assert first["family"] == "closed_303_family" and first["residue"] == 42
    assert first["tape"] == "001001111" and (first["D00"], first["D11"]) == (2, 3)
    witness = dict(first)
    witness["first_two_scalars"] = "00"
    witness["second_image"] = "303"+"13"*42+"03"
    witness["complete_guarded_fiber_size"] = 6
    # All-length cached classification: 303(13)^42 has prefix30313 and
    # 41 additional 13 blocks, so its complete guarded fiber has size six.
    assert ["30313", "13", [0,0,6]] in bounded["classification"]["patterns"]
    q6 = bounded["counterexample"]
    exact_old_witness = record("saved_Q6_D12_witness", None, q6["k"],
                               q6["full_successful_tape"],
                               q6["complete_two_step_fiber"],
                               original=q6["original"], original_length=q6["original_length"])
    assert (exact_old_witness["D00"], exact_old_witness["D11"]) == (10,2)
    result = {"schema": "rule30.repeat-value-budget-audit.v1",
              "scope": {"local_terminal_toggle_identity_proved": True,
                        "restricted_Q2_ge_2_to_D11_refuted": True,
                        "complete_original_value_split_bound_proved": False,
                        "complete_original_value_split_bound_refuted": False,
                        "period_two_excluded": False,
                        "new_trajectories_or_counts_computed": False},
              "local_table": terminal_toggle_table(),
              "local_encoding_scope": "Toggle terminal original high only when r>=2, so the legal origin is untouched. A nonempty scalar-0 class automatically has r>=2.",
              "proposed_unrestricted_inequalities": ["G*2^D00 <= 2^(2r-1)", "G >= 2^D11"],
              "conditional_consequence": "Their product implies D00+D11 <= 2r-1; neither is proved here.",
              "summaries": summaries, "restricted_counterexample": witness,
              "saved_Q6_D12_witness_split": exact_old_witness,
              "cached_residue_records": records,
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in (Path(__file__),)+SOURCES}}
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "local_cases": 32,
                      "cached_residue_records": len(records), "summaries": summaries,
                      "restricted_witness": witness,
                      "unrestricted_split_proved": False}, indent=2))


if __name__ == "__main__":
    main()
