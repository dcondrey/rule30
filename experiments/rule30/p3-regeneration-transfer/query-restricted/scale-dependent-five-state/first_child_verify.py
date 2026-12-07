"""First-child-only check of the scale-dependent five-state consumer."""
from __future__ import annotations

import argparse
import hashlib
import json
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
    args = parser.parse_args()
    assert args.first_only, "Only the first specified child is implemented"
    rows = source_rows(544)
    first = check_context(rows, 1024, 512, 16)
    assert first["state"] == 1 and first["required_outer_xor"] == 1
    assert first["predicted_outer_xor"] == 1 and first["status"] == "PASS"
    assert first["selected_clock"] == 544 and first["physical_center"] == first["predicted_center"] == 0
    report = {"status": "PASS", "scope": "First specified child alone, no full consumer or work bound",
              "first_child": first,
              "spec_sha256": hashlib.sha256((HERE / "first_transport_spec.md").read_bytes()).hexdigest()}
    (HERE / "first_child_verification.json").write_text(json.dumps(report, indent=2) + "\n")
    (HERE / "first_child_verify.py").write_bytes(Path(__file__).read_bytes())
    print(json.dumps({key: first[key] for key in
                      ("root_clock", "start", "width", "state", "required_outer_xor",
                       "predicted_outer_xor", "selected_clock", "physical_center", "status")}, indent=2))


if __name__ == "__main__":
    main()
