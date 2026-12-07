"""Check the OEIS note's identities; finite checks support its analytic proof."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "experiments/overnight-arms/anf/verify_c1_proof.py"
SAVED_COUNTS = ROOT / "experiments/overnight-arms/anf/wedge-bitsliced.json"
DRAFT = [
    1, 1, 5, 5, 15, 33, 65, 117, 253, 505, 1117, 1895, 4415, 7821,
    16851, 31829, 65675, 130797, 266065, 515597, 1064045, 2077175,
    4208915, 8373777, 16783329, 33572337, 67281561, 134013621,
    268620691, 536644125, 1071986037, 2148653985,
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def draft_count(n: int) -> int:
    def f(m: int, x: int, k: int = 1) -> int:
        for u in range(m):
            k &= ~x >> (2 * m - u) & 1
            x = 2 * x ^ (x | x >> 1)
        return k & x >> m & 1

    return sum(f(n, x) for x in range(0, 2 << (2 * n), 2))


def main() -> None:
    spec = importlib.util.spec_from_file_location("independent_wedge", SOURCE)
    require(spec is not None and spec.loader is not None, "Cannot load wedge checker")
    wedge = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wedge)
    tables = {0: {(): 0}, **{n: wedge.h_table(n) for n in range(1, 11)}}
    weights = [sum(tables[n].values()) for n in range(1, 11)]
    require(weights == DRAFT[:10], "Independent wedge weights differ from draft")
    require([draft_count(n) for n in range(1, 8)] == DRAFT[:7], "Draft program differs")
    checks = []
    for n in range(2, 11):
        fibers = Counter()
        first_weight = second_weight = overlap = 0
        for v, h in tables[n].items():
            row = wedge.build_row(n, v)
            for u in range(n):
                require(row[n - 2 * u] == tables[u][v[:u]], f"Wedge graph: n={n}, u={u}")
            w = tuple(v[k] ^ (tables[k][v[:k]] | v[k - 1]) for k in range(1, n))
            a = v[-1] | tables[n - 1][v[:-1]]
            b = tables[n - 1][w]
            require(h == a ^ b, f"Self-similarity identity: n={n}")
            fibers[w] += 1
            first_weight += a
            second_weight += b
            overlap += a & b
        previous = weights[n - 2]
        require(len(fibers) == 1 << (n - 1) and set(fibers.values()) == {2}, f"Fibers: n={n}")
        require(first_weight == previous + (1 << (n - 1)), f"First weight: n={n}")
        require(second_weight == 2 * previous, f"Second weight: n={n}")
        require(weights[n - 1] == first_weight + second_weight - 2 * overlap, f"XOR weight: n={n}")
        require(weights[n - 1] % 2 == previous % 2 == 1, f"Parity: n={n}")
        checks.append({"n": n, "weight": weights[n - 1], "all_identities": True})

    degrees = []
    for n in range(1, 7):
        size = 2 * n + 1
        coefficients = []
        for assignment in range(1 << size):
            row = [(assignment >> j) & 1 for j in range(size)]
            for _ in range(n):
                row = wedge.step(row)
            coefficients.append(row[0])
        for j in range(size):
            for mask in range(len(coefficients)):
                if mask & (1 << j):
                    coefficients[mask] ^= coefficients[mask ^ (1 << j)]
        monomials = {mask for mask, coefficient in enumerate(coefficients) if coefficient}
        degree = max(mask.bit_count() for mask in monomials)
        require(degree == (2 if n == 1 else 2 * n - 1), f"Degree: n={n}")
        if n == 2:
            require(monomials == {1, 8, 16, 10, 18, 12, 20, 24, 26, 28}, "Displayed f_2 expansion")
        if n >= 3:
            top = {mask for mask in monomials if mask.bit_count() == degree}
            require(top == {((1 << size) - 1) ^ 3}, f"Unique top monomial: n={n}")
        degrees.append({"n": n, "degree": degree})

    saved = {record["t"]: record["M"] for record in json.loads(SAVED_COUNTS.read_text())}
    require([saved[n] for n in range(1, 33)] == DRAFT, "Retained 32 terms differ from draft")
    note = HERE / "a400898.txt"
    note.read_text(encoding="ascii")
    files = [note, Path(__file__).resolve(), SOURCE, SAVED_COUNTS]
    receipt = {
        "status": "PASS",
        "scope": "Finite checks of the all-n analytical proof; no finite check alone proves the theorem.",
        "pointwise_wedge_and_recursion_checks": checks,
        "draft_program_independent_match_n": [1, 7],
        "degree_checks": degrees,
        "retained_data_match_n": [1, 32],
        "retained_data_recomputed_through_n": 10,
        "submission_correction": "Degree is 2n-1 for n>=2; degree at n=1 is 2.",
        "sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files},
    }
    (HERE / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps({key: value for key, value in receipt.items() if key != "sha256"}, indent=2))


if __name__ == "__main__":
    main()
