"""Exact local controls for the pair-preimage loop counterconstruction."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def local(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def bits(word: str) -> tuple[int, ...]:
    return tuple(map(int, word))


def physical_image(word: str) -> str:
    row = bits(word)
    n = len(row)
    return "".join(
        str(local(row[(i - 1) % n], row[i], row[(i + 1) % n]))
        for i in range(n)
    )


def characteristic_image(word: str) -> str:
    row = bits(word)
    n = len(row)
    return "".join(
        str(local(row[i], row[(i + 1) % n], row[(i + 2) % n]))
        for i in range(n)
    )


def has_010(word: str) -> bool:
    row = bits(word)
    n = len(row)
    return any(
        tuple(row[(i + j) % n] for j in range(3)) == (0, 1, 0)
        for i in range(n)
    )


def controls() -> dict:
    loops = {
        "Z": ("0", "1", "0"),
        "B": ("0000101", "1101000", "0011011"),
    }
    expected_path = [
        (0, 3), (0, 2), (0, 1), (1, 2),
        (2, 0), (1, 0), (2, 1), (0, 3),
    ]
    edge_checks = 0
    for name, (first, second, output) in loops.items():
        assert characteristic_image(first) == characteristic_image(second) == output
        # The physical image differs only by the explicitly declared shift.
        assert physical_image(first) == physical_image(second) == output[-1:] + output[:-1]
        path = []
        for i in range(len(first) + 1):
            s = 2 * int(first[i % len(first)]) + int(first[(i + 1) % len(first)])
            t = 2 * int(second[i % len(second)]) + int(second[(i + 1) % len(second)])
            path.append((s, t))
        assert path[0] == path[-1] == (0, 3)
        assert all(s != t for s, t in path)
        if name == "B":
            assert path == expected_path
        edge_checks += len(first)

    seam_checks = 0
    for left, right in itertools.product(loops, repeat=2):
        first, second, output = (
            loops[left][i] + loops[right][i] for i in range(3)
        )
        assert characteristic_image(first) == characteristic_image(second) == output
        assert not has_010(output)
        seam_checks += 1

    assert loops["B"][0][3:6] == "010"
    assert loops["B"][1][2:5] == "010"

    periodic_orbit = ["1110"]
    for _ in range(8):
        periodic_orbit.append(physical_image(periodic_orbit[-1]))
    assert periodic_orbit == [
        "1110", "1000", "1101", "0001", "1011",
        "0010", "0111", "0100", "1110",
    ]
    assert len(set(periodic_orbit[:-1])) == 8
    membership_E = [not has_010(word) for word in periodic_orbit[:-1]]
    assert membership_E == [True, False] * 4
    # Four strict-right bits distinguish all eight rows, so the center is
    # deterministic given the strict right tail under their invariant law.
    right_prefixes = [word[1:] + word[:1] for word in periodic_orbit[:-1]]
    assert len(set(right_prefixes)) == 8

    return {
        "return_loop_edges": edge_checks,
        "ordered_two_loop_seams": seam_checks,
        "internal_010_witnesses": 2,
        "pair_state_return_path": expected_path,
        "periodic_event_control": periodic_orbit,
        "event_E_memberships": membership_E,
        "invariant_eight_cycle_right_prefixes": right_prefixes,
        "scope": (
            "Local all-concatenation reduction and invariant event control; "
            "no invariant-law counterexample to reverse-entropy rigidity."
        ),
    }


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    report = HERE / "PAIR-AMBIGUITY-CONTROL.md"
    if args.report_sha:
        assert sha256(report) == args.report_sha, "Source differs from approved hash"
    if args.write_receipt and not args.report_sha:
        parser.error("--write-receipt requires --report-sha")
    receipt = {
        "status": "PASS",
        "controls": controls(),
        "sha256": {
            report.name: sha256(report),
            Path(__file__).name: sha256(Path(__file__)),
        },
        "evidence_scope": "Alternative ambiguity control; the invariant eight-cycle disproves event invariance.",
    }
    destination = (
        HERE / "pair-ambiguity-verification.json"
        if args.write_receipt else Path("/tmp/rule30-pair-ambiguity-verification.json")
    )
    destination.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": "PASS", "receipt": str(destination), "controls": receipt["controls"]}))


if __name__ == "__main__":
    main()
