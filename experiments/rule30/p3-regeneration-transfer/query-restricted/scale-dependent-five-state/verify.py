"""Isolated child checks of the preregistered five-state scale transport."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path("/Volumes/A/researchpapers/13-rule30")
HERE = ROOT / "experiments/rule30/p3-regeneration-transfer/query-restricted/scale-dependent-five-state"


def truth(rule: int, left: int, center: int, right: int) -> int:
    return (rule >> (4 * left + 2 * center + right)) & 1


def step(row: set[int], rule: int) -> set[int]:
    if not row:
        return set()
    return {j for j in range(min(row) - 1, max(row) + 2)
            if truth(rule, int(j - 1 in row), int(j in row), int(j + 1 in row))}


def source_rows(end: int) -> list[set[int]]:
    rows = [{0}]
    for _ in range(end):
        rows.append(step(rows[-1], 30))
    return rows


def scale_bits(n: int, a: int, m: int) -> tuple[int, int, int]:
    nu = (n % 32) // 16
    chi = ((a // (2 * m)) ^ (n // (4 * m))) & 1
    kappa = ((a // (2 * m)) ^ (a // (4 * m)) ^ (n // (4 * m))) & 1
    return nu, chi, kappa


def state(e: int, q: int, chi: int) -> int:
    value = e + 2 * q
    return 4 if value == 1 and chi else value


def transport(nu: int, value: int, kappa: int) -> int:
    if value in (2, 3):
        return 0
    if value == 1:
        return 1 ^ nu
    if value == 4:
        return nu
    if value == 0:
        return kappa ^ nu
    raise ValueError("Invalid five-state record")


def check_context(rows: list[set[int]], n: int, a: int, m: int) -> dict:
    assert n > 0 and n & (n - 1) == 0
    assert m > 0 and m & (m - 1) == 0
    assert n // 2 <= a and a + 2 * m <= n and a % (2 * m) == 0
    linear = rows[a]
    for _ in range(m):
        linear = step(linear, 150)
    e, u, v = [int(j in rows[a + m]) ^ int(j in linear) for j in (0, -m, m)]
    for j, expected in ((0, e), (-m, u), (m, v)):
        assert expected == (int(j in rows[a + m]) ^ int(j - m in rows[a]) ^
                            int(j in rows[a]) ^ int(j + m in rows[a]))
    q, r = u * v, u ^ v
    nu, chi, kappa = scale_bits(n, a, m)
    value = state(e, q, chi)
    predicted = transport(nu, value, kappa)
    late_linear = rows[a + m]
    for _ in range(m):
        late_linear = step(late_linear, 150)
    late = int(0 in rows[a + 2 * m]) ^ int(0 in late_linear)
    parent_linear = rows[a]
    for _ in range(2 * m):
        parent_linear = step(parent_linear, 150)
    parent = int(0 in rows[a + 2 * m]) ^ int(0 in parent_linear)
    assert parent == e ^ r ^ late
    actual_center = int(0 in rows[a + 2 * m])
    predicted_center = int(0 in parent_linear) ^ e ^ predicted ^ late
    return {"root_clock": n, "start": a, "width": m, "site": 0,
            "n_mod_32": n % 32, "start_mod_2m": a % (2 * m),
            "nu": nu, "chi": chi, "kappa": kappa,
            "E": e, "U": u, "V": v, "Q": q, "state": value,
            "required_outer_xor": r, "predicted_outer_xor": predicted,
            "selected_clock": a + 2 * m, "physical_center": actual_center,
            "predicted_center": predicted_center, "late_correction": late,
            "status": "PASS" if predicted == r else "KILL",
            "complete_original_rule_rows": {str(t): sorted(rows[t]) for t in (a, a + m, a + 2 * m)}}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--first-only", action="store_true")
    parser.add_argument("--scale-lift-only", action="store_true")
    parser.add_argument("--continuation", action="store_true")
    args = parser.parse_args()
    if not any((args.first_only, args.scale_lift_only, args.continuation)):
        for mode in ("--first-only", "--scale-lift-only", "--continuation"):
            subprocess.run([sys.executable, str(Path(__file__).resolve()), mode], check=True, cwd=ROOT)
        return
    assert sum((args.first_only, args.scale_lift_only, args.continuation)) == 1, "Select one test phase"
    if args.continuation:
        previous = json.loads((HERE / "first_child_verification.json").read_text())
        lifted = json.loads((HERE / "scale_lift_verification.json").read_text())
        assert previous["status"] == lifted["status"] == "PASS"
        assert previous["spec_sha256"] == hashlib.sha256((HERE / "first_transport_spec.md").read_bytes()).hexdigest()
        rows = source_rows(1024)
        tested = []
        witness = None
        for m in (32, 64, 128, 256):
            for a in range(512, 1024 - 2 * m + 1, 2 * m):
                context = check_context(rows, 1024, a, m)
                tested.append({k: v for k, v in context.items() if k != "complete_original_rule_rows"})
                if context["status"] == "KILL":
                    witness = context
                    break
            if witness is not None:
                break
        assert witness is not None, "No witness: initialization and recursive transport still require proof"
        report = {"status": "PASS", "attempt_status": "KILL", "perspective": 2,
                  "scope": "Unchanged preregistered five-state scale transport; no universal impossibility",
                  "first_child_tested_alone": True, "scale_lift_tested_alone": True,
                  "spec_sha256": previous["spec_sha256"],
                  "tested_until_first_failure": tested, "blocking_witnesses": [witness],
                  "next_perspective": "NONLOCAL (3), before leaf initialization"}
        (HERE / "blocking_witnesses.json").write_text(json.dumps(report, indent=2) + "\n")
        kill = f"""B) KILL — SCALE-DEPENDENT five-state early-cancellation transport

The first uncertain inference was tested ALONE on the actual singleton and passed: n=1024,m=16,a=512, state=1, outer XOR=1, selected clock544, center=0. The next isolated scale lift m=32,a=512 also passed (state3, outer XOR0, center at576=0). Both tests preceded this continuation and any recursive constructor.

The UNCHANGED preregistered rule now fails: n={witness['root_clock']},m={witness['width']},a={witness['start']},j=0. Scale metadata is n mod32={witness['n_mod_32']}, a mod2m={witness['start_mod_2m']}, nu={witness['nu']}, chi={witness['chi']}, kappa={witness['kappa']}. Actual defects (E,U,V)=({witness['E']},{witness['U']},{witness['V']}), compressed product Q={witness['Q']}, encoded state={witness['state']}. Required outer XOR U XOR V={witness['required_outer_xor']}; G returns {witness['predicted_outer_xor']}.

With the linear parent and late correction independently exact, the changing selected center at clock{witness['selected_clock']} is {witness['physical_center']}; proposed readout is {witness['predicted_center']}. The identity checked is D(a,2m,0)=E XOR U XOR V XOR D(a+m,m,0). Full original-singleton truth-table rows and separately evolved Rule150 shadow rows certify the witness. The reference rows are verification data, not growing intermediate boundaries of a proposed fast constructor.

Backtrack at this witness: no lookup exception and no remaining consumer is implemented. Fifth state carries the intended outer XOR instead of full product leaves, but that interpretation fails under this child transport. Five payload labels plus O(log n) scale metadata do not prove a descriptor bound. Initialization of E/Q, every child, arithmetic width, copying, directories, stack and readout remain unproved; no less-than-n/2 record bound or o(n) work claim follows.

Scope: this exact encoding and scale transport from first_transport_spec.md. This is not a universal five-state or scale-dependent impossibility theorem. Next perspective is NONLOCAL (3), cancellation by inspecting directory/stack BEFORE leaf initialization; do not repeat the four-state or this five-state rule.

Durable certificates: {HERE / 'first_child_verification.json'}, {HERE / 'scale_lift_verification.json'}, {HERE / 'blocking_witnesses.json'}. Reproduce with uv run --offline --no-project python {HERE / 'verify.py'} --continuation.
"""
        Path("/tmp/p3_attempt.md").write_text(kill)
        (HERE / "attempt.md").write_text(kill)
        (HERE / "verify.py").write_bytes(Path(__file__).read_bytes())
        print(json.dumps({key: witness[key] for key in
                          ("root_clock", "start", "width", "E", "U", "V", "Q", "chi", "kappa", "state",
                           "required_outer_xor", "predicted_outer_xor", "selected_clock",
                           "physical_center", "predicted_center", "status")}, indent=2))
        return
    if args.scale_lift_only:
        previous = json.loads((HERE / "first_child_verification.json").read_text())
        assert previous["status"] == "PASS"
        assert previous["spec_sha256"] == hashlib.sha256((HERE / "first_transport_spec.md").read_bytes()).hexdigest()
        rows = source_rows(576)
        lifted = check_context(rows, 1024, 512, 32)
        report = {"status": lifted["status"], "scope": "Scale-lifted child alone, no full consumer",
                  "scale_lifted_child": lifted, "first_child_was_tested_alone": True}
        (HERE / "scale_lift_verification.json").write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps({key: lifted[key] for key in
                          ("root_clock", "start", "width", "E", "Q", "chi", "kappa", "state",
                           "required_outer_xor", "predicted_outer_xor", "selected_clock",
                           "physical_center", "predicted_center", "status")}, indent=2))
        if lifted["status"] == "KILL":
            kill = f"""KILL — perspective 2: scale-dependent five-state transport

The first specified child was tested ALONE and passed: n=1024,m=16,a=512, state=1, R=1, selected clock 544, center=0.

The pre-registered SAME rule fails at the next larger block: n=1024,m=32,a=512, n mod32=0, a mod64=0, chi={lifted['chi']}, kappa={lifted['kappa']}. Actual (E,U,V)=({lifted['E']},{lifted['U']},{lifted['V']}), Q={lifted['Q']}, encoded state={lifted['state']}. Required outer XOR={lifted['required_outer_xor']}; G returns {lifted['predicted_outer_xor']}. With all other contributions exact, selected physical center at {lifted['selected_clock']} is {lifted['physical_center']}, while the proposed consumer returns {lifted['predicted_center']}.

Backtrack immediately. No lookup exception and no remainder of the consumer is implemented. The payload would have only five labels and O(log n) metadata, but its child transport is incorrect. No fewer-than-n/2 record bound or total o(n) theorem can be claimed. Acquisition of its source signature was never assumed free.

This kills the exact scale-dependent five-state rule specified in first_transport_spec.md, not every five-state or scale-dependent algorithm. n mod32 alone cannot distinguish starts at the same n. Here even the added scaled-start bits fail.

Original singleton Rule 30 truth-table rows and independently evolved Rule 150 shadow rows certify every defect and the actual center. These are verification data, not intermediate rows in a fast constructor.

First-child certificate: {HERE / 'first_child_verification.json'}
Larger-block witness: {HERE / 'scale_lift_verification.json'}
Next perspective: NONLOCAL (3), with cancellation before leaf initialization.
"""
            Path("/tmp/p3_attempt.md").write_text(kill)
            (HERE / "attempt.md").write_text(kill)
            (HERE / "verify.py").write_bytes(Path(__file__).read_bytes())
        return
    rows = source_rows(544)
    first = check_context(rows, 1024, 512, 16)
    assert first["state"] == 1 and first["required_outer_xor"] == 1
    assert first["predicted_outer_xor"] == 1 and first["status"] == "PASS"
    assert first["selected_clock"] == 544 and first["physical_center"] == first["predicted_center"] == 0
    report = {"status": "PASS", "scope": "First specified child alone, no full consumer or work bound",
              "first_child": first,
              "spec_sha256": hashlib.sha256((HERE / "first_transport_spec.md").read_bytes()).hexdigest()}
    (HERE / "first_child_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    if not (HERE / "first_child_verify.py").exists():
        (HERE / "first_child_verify.py").write_bytes(Path(__file__).read_bytes())
    print(json.dumps({key: first[key] for key in
                      ("root_clock", "start", "width", "state", "required_outer_xor",
                       "predicted_outer_xor", "selected_clock", "physical_center", "status")}, indent=2))


if __name__ == "__main__":
    main()
