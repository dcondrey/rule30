"""Independent local controls for the periodic-pin appendix.

The all-period equivalence and all-length truncation statements are written
proofs. These checks validate the kernel, the finite torus certificate, and
small examples of the retained triangular trace bijection.
"""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RULE30 = (0, 1, 1, 1, 1, 0, 0, 0)
COLUMNS = ("0101", "0111", "1001", "1100", "0100", "0100", "1100")


def kernel(x, c=0):
    return (x >> 1) ^ (x | (x << 1)) ^ (c * (1 - (x & 1)))


def literal_step(x, c):
    # Bit j is physical cell -j-1; the prescribed boundary is cell zero.
    result = 0
    for j in range(x.bit_length() + 1):
        deep = (x >> (j + 1)) & 1
        middle = (x >> j) & 1
        near = c if j == 0 else (x >> (j - 1)) & 1
        result |= RULE30[4 * deep + 2 * middle + near] << j
    return result


def trace(x, n):
    out = []
    for _ in range(n):
        out.append(x & 1)
        x = literal_step(x, 0)
    return out


def main():
    kernel_cases = 0
    feedback_cases = 0
    for x in range(8):
        for c in (0, 1):
            assert kernel(x, c) == literal_step(x, c)
            kernel_cases += 1
            for next_c in (0, 1):
                if c and (x & 1) != 1 - next_c:
                    continue
                assert kernel(x, c) == kernel(x, 0) ^ (c * next_c)
                feedback_cases += 1
    assert kernel(0, 1) != kernel(0, 0) ^ (1 * 0)

    # The complete finite torus, using the numerical Rule 30 truth table.
    for j, col in enumerate(COLUMNS):
        for t in range(4):
            deep = int(COLUMNS[(j + 1) % 7][t])
            middle = int(col[t])
            near = int(COLUMNS[(j - 1) % 7][t])
            assert int(col[(t + 1) % 4]) == RULE30[4 * deep + 2 * middle + near]

    rows = [
        tuple(int(COLUMNS[(j + 1) % 7][t]) for j in range(7))
        for t in range(4)
    ]
    assert rows[0] == tuple(map(int, "0110010"))
    assert rows[2] == tuple(map(int, "1000000"))
    # Check both the ordinary periodic interior and the modified zero wall.
    for t in range(4):
        row, nxt = rows[t], rows[(t + 1) % 4]
        for j in range(7):
            deep, middle = row[(j + 1) % 7], row[j]
            assert nxt[j] == RULE30[4 * deep + 2 * middle + row[(j - 1) % 7]]
            near = 0 if j == 0 else row[j - 1]
            assert nxt[j] == RULE30[4 * deep + 2 * middle + near]
    assert [row[0] for row in rows] == [0, 1, 1, 1]
    assert [rows[(t + 2) % 4][0] for t in range(4)] == [1, 1, 0, 1]

    truncations = []
    for r in (0, 1, 3, 7):
        n = 2 * r + 2
        seeds = [sum(row[j % 7] << j for j in range(n)) for row in (rows[0], rows[2])]
        traces = [trace(seed, n) for seed in seeds]
        assert [bits[0] for bits in traces] == [0, 1]
        for phase, bits in zip((0, 2), traces):
            assert bits == [rows[(t + phase) % 4][0] for t in range(n)]
            assert bits[1::2] == [1] * (r + 1)
        truncations.append({"R": r, "width": n, "seeds": seeds, "traces": traces})

    prefix_counts = []
    for n in range(1, 7):
        values = {tuple(trace(x, n)) for x in range(1 << n)}
        assert len(values) == 1 << n
        prefix_counts.append({"width": n, "distinct_prefixes": len(values)})

    sources = [
        "experiments/rule30/p1-period2-invariant/RESULTS-FORWARD-BOUNDARY-CENSUS.md",
        "experiments/rule30/p1-period2-invariant/r-structure/theory-s3/refute-knot-theory.md",
        "docs/rule30/RESULTS-other/RESULTS-ladder-rung2-periodic-realizability.md",
        "experiments/rule30/sampled-trace-reconstruction/RESULTS.md",
    ]
    receipt = {
        "status": "pass",
        "kernel_cases": kernel_cases,
        "pin_conditioned_feedback_cases": feedback_cases,
        "torus_cells": 28,
        "periodic_interior_and_zero_wall_cases": 56,
        "torus_columns_leftward": COLUMNS,
        "periodic_rows_nearest_to_farthest": rows,
        "lag_two_left_defect": [1, 0, 1, 0],
        "truncation_controls": truncations,
        "triangular_prefix_controls": prefix_counts,
        "negative_control": {"x": 0, "c": 1, "next_c": 0, "actual": 1, "unguarded_formula": 0},
        "evidence_scope": "Complete local identities and finite periodic certificate; small prefix and truncation controls. The all-period and all-R statements use written proofs.",
        "checker_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_sha256": {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in sources},
    }
    target = HERE / "pin_forcing_appendix_verification.json"
    target.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({"status": receipt["status"], "kernel_cases": kernel_cases, "feedback_cases": feedback_cases, "torus_cells": 28, "receipt": str(target)}))


if __name__ == "__main__":
    main()
