"""Independent local controls for the written periodic-mask language proof."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def local(a: int, b: int, c: int) -> int:
    return (30 >> (4 * a + 2 * b + c)) & 1


def step_left(row: set[int], boundary: int = 0) -> set[int]:
    def get(i: int) -> int:
        return boundary if i == 0 else int(i in row)

    return {
        i
        for i in range(min(row, default=0) - 1, 0)
        if local(get(i - 1), get(i), get(i + 1))
    }


def controls() -> dict:
    for a, b, c in itertools.product((0, 1), repeat=3):
        y = local(a, b, c)
        assert y == (a ^ (b | c))
        assert a == (y ^ (b | c))
    assert local(0, 0, 1) == 1
    assert local(0, 0, 0) == 0

    row = {-1}
    integer = 1
    rows, integers, output = [], [], []
    for _ in range(3):
        rows.append(sorted(row))
        integers.append(integer)
        output.append(int(-1 in row))
        assert integer == sum(1 << (-i - 1) for i in row)
        row = step_left(row)
        integer = (integer >> 1) ^ (integer | (integer << 1))
    assert rows == [[-1], [-2, -1], [-3, -2]]
    assert integers == [1, 3, 6]
    assert output == [1, 1, 0]

    for r, second in itertools.product((0, 1), repeat=2):
        successor = local(0, r, second)
        assert successor == (r | second)
        assert successor >= r
    assert step_left(set()) == set()
    injected = step_left(set(), boundary=1)
    assert injected == {-1}
    assert step_left(injected, boundary=0) == {-2, -1}
    return {
        "truth_table_and_inverse_cases": 8,
        "left_edge_gates": 2,
        "zero_wall_left_rows": rows,
        "independent_integer_rows": integers,
        "incompatible_right_trace_prefix": output,
        "right_monotonicity_cases": 4,
        "zero_seed_exception": True,
        "single_boundary_one_injects_nonzero_left_row": True,
    }


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write-receipt", action="store_true")
    parser.add_argument("--report-sha")
    args = parser.parse_args()
    report = HERE / "RESULTS.md"
    if args.report_sha is not None:
        assert digest(report) == args.report_sha, "Report differs from approved hash"
    if args.write_receipt and args.report_sha is None:
        parser.error("--write-receipt requires --report-sha")

    paths = [
        report,
        Path(__file__).resolve(),
        ROOT / "experiments/rule30/local-manifold-coordinates/RESULTS-MASK-FIBERS.md",
        ROOT / (
            "experiments/rule30/p1-period2-invariant/uc/"
            "r1-r1zero-prove-driven-lhp-column-minus-one-aperiodic-direct/PROOF.md"
        ),
    ]
    receipt = {
        "status": "PASS",
        "scope": "Finite local controls only; the infinite theorem has a written proof.",
        "controls": controls(),
        "sha256": {str(path.relative_to(ROOT)): digest(path) for path in paths},
    }
    destination = (
        HERE / "verification.json"
        if args.write_receipt
        else Path("/tmp/rule30-periodic-mask-language-verification.json")
    )
    destination.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "receipt": str(destination), "controls": receipt["controls"]}))


if __name__ == "__main__":
    main()
