"""Exact finite certificates for the rank-one local-transport theorem.

No matrix search: verify the full incidence relation and explicit field /
Boolean examples of both classified cases and the annihilating escape.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path


PERM = {"A": (0, 3, 2, 1), "B": (1, 2, 3, 0), "C": (3, 2, 1, 0)}
PSI = ("A", "B", "C", "C")


def outer(u, v):
    return [[a * b for b in v] for a in u]


def mul(a, b, boolean=False):
    n = len(a)
    result = [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)]
              for i in range(n)]
    return [[int(bool(entry)) for entry in row] for row in result] if boolean else result


def nonzero(a):
    return any(any(row) for row in a)


def identity(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def example(case):
    n = 4 if case == "first_digit" else 5
    columns = [[int(i == d) for i in range(n)] for d in range(4)]
    row = ([1] * 4 if n == 4 else [1, 1, 1, 1, 0])
    if case == "zero_pairs":
        row = [0, 0, 0, 0, 1]
    digit = [outer(column, row) for column in columns]
    transport = {}
    for state, perm in PERM.items():
        matrix = [[0] * n for _ in range(n)]
        for d, e in enumerate(perm):
            matrix[e][d] = 1
        if case == "zero_pairs":
            matrix[4][4] = 1
        transport[state] = matrix
    return digit, transport


def verify():
    preimages = {e: sorted({d for perm in PERM.values() for d in range(4)
                            if perm[d] == e}) for e in range(4)}
    assert preimages == {0: [0, 3], 1: [0, 2, 3], 2: [1, 2], 3: [0, 1, 2]}
    connected = {0}
    for output in (0, 1, 2):
        assert connected.intersection(preimages[output])
        connected.update(preimages[output])
    assert connected == set(range(4))
    records = []
    edge_checks = pair_checks = 0
    for case in ("first_digit", "singular_transport", "zero_pairs"):
        matrices, transports = example(case)
        for boolean in (False, True):
            for state, perm in PERM.items():
                for d, e in enumerate(perm):
                    left = mul(transports[state], matrices[d], boolean)
                    right = mul(matrices[e], transports[PSI[e]], boolean)
                    assert left == right and nonzero(left)
                    edge_checks += 1
            for d in range(4):
                for f in range(4):
                    value = mul(matrices[d], matrices[f], boolean)
                    assert (not nonzero(value)) if case == "zero_pairs" else value == matrices[d]
                    pair_checks += 1
            for word in ((0,), (0, 1), (0, 3, 2, 1), (2, 1, 3, 0, 2)):
                value = identity(len(matrices[0]))
                for digit in word:
                    value = mul(value, matrices[digit], boolean)
                expected = matrices[word[0]] if len(word) == 1 or case != "zero_pairs" else [[0] * 5 for _ in range(5)]
                assert value == expected
        records.append({"case": case, "dimension": len(matrices[0]),
                        "digit_matrices": matrices, "transport_matrices": transports,
                        "all_local_products_nonzero": True,
                        "all_pair_products_zero": case == "zero_pairs"})
    # Completely annihilating transport is a genuine escape from the
    # hypothesis, but supplies only zero equations.
    units = [outer([int(i == d // 2) for i in range(2)],
                   [int(i == d % 2) for i in range(2)]) for d in range(4)]
    zero = [[0, 0], [0, 0]]
    for state, perm in PERM.items():
        for d, e in enumerate(perm):
            assert mul(zero, units[d]) == mul(units[e], zero) == zero
    assert mul(units[0], units[0]) != mul(units[0], units[2])
    return {"output_preimages": preimages, "row_line_connectivity_outputs": [0, 1, 2],
            "nonannihilating_examples": records, "local_edge_checks": edge_checks,
            "pair_product_checks": pair_checks,
            "degenerate_example": {"digit_matrices": units, "all_transports": zero,
                                   "all_local_products_zero": True,
                                   "distinguishing_words": [[0, 0], [0, 2]]},
            "product_only_marked_query_collision": {"words": [[0, 0], [0, 1]],
                                                     "position": 1, "low_bits": [0, 1]}}


def main():
    here = Path(__file__).resolve()
    root = here.parents[2]
    report = root / "docs/rule30/RESULTS-p3-rank-one-transport.md"
    result = {"schema": "rule30.p3-rank-one-transport.v1", "verification": verify(),
              "source_sha256": {str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, report)},
              "scope": "Rank-one digit matrices with nonzero local transport products: products are zero or first-digit/length only. Field and Boolean versions. Not a P3 algorithm lower bound."}
    here.with_name("p3-rank-one-transport.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "local_edge_checks": result["verification"]["local_edge_checks"],
                      "pair_product_checks": result["verification"]["pair_product_checks"]}, indent=2))


if __name__ == "__main__":
    main()
