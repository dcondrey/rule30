"""Exact audit of a proposed fixed-width temporal nilpotence model.

Verify its stated four-state matrix arithmetic, then distinguish that machine
from the exact guarded Z scan. Check all eight scan memories, a lost-memory
counterexample, and an actual synchronized trajectory that still grows.
No original census, temporal-depth extension, or mortality proof is performed.
"""
from __future__ import annotations

import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, step
from lower_multiplicity_certificate import bulk

OUT = HERE / "temporal-operator-audit.json"
PAIRS = ((0, 0), (0, 1), (1, 0), (1, 1))
MEMORIES = tuple(product((0, 1), repeat=3))
PREFIXES = ("201", "32", "20", "22", "30", "2", "200", "3")
A0 = [[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 1, 0], [1, 0, 1, 0]]
A1 = [[0, 0, 0, 1], [0, 1, 0, 1], [0, 1, 0, 0], [0, 0, 0, 0]]


def text(w):
    return "".join(map(str, w))


def multiply(a, b):
    return [[sum(a[i][k]*b[k][j] for k in range(len(b)))
             for j in range(len(b[0]))] for i in range(len(a))]


def proposed_machine():
    matrices = [[[0]*4 for _ in range(4)] for _ in range(2)]
    rows = []
    for i, (u, v) in enumerate(PAIRS):
        for x in (0, 1):
            y = u ^ (v | x)
            j = PAIRS.index((x, y))
            matrices[y][i][j] += 1
            rows.append({"state": [u, v], "input": x, "output": y,
                         "following": [x, y]})
    assert matrices == [A0, A1]
    m = multiply(A0, A1)
    square = multiply(m, m)
    assert m == [[0, 0, 0, 1], [0, 0, 0, 0], [0, 1, 0, 0], [0, 1, 0, 1]]
    assert square == [[0, 1, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0], [0, 1, 0, 1]]
    assert multiply(square, m) == square
    return {"transitions": rows, "A0": A0, "A1": A1,
            "A0A1": m, "square": square, "cube_equals_square": True,
            "these_labels_are_chronological_Z_scalars": False}


def scan_symbol(memory, x):
    u, v, p = memory
    a, b = x >> 1, x & 1
    vv = v ^ (p | b)
    uu = u ^ (vv | a)
    return (uu, vv, a), 2*uu+vv


def phi(memory):
    u, v, p = memory
    return (1, (-1)**u, (-1)**(u ^ v), (-1)**(u ^ v ^ p))


def memory_certificate(oracle, attempts):
    rows, vectors, witnesses = [], {}, []
    for memory, prefix_text in zip(MEMORIES, PREFIXES):
        prefix = tuple(map(int, prefix_text))
        emitted, found = bulk(prefix)
        assert found == memory and prefix[0] >= 2
        witnesses.append({"prefix": prefix_text, "bulk_output": text(emitted),
                          "memory": memory, "signed_vector": phi(memory)})
        guard_vector = []
        for x in range(4):
            following, y = scan_symbol(memory, x)
            output, found = bulk(prefix+(x,))
            assert found == following and output == emitted+(y,)
            actual = oracle_step(prefix+(x,), oracle)
            assert actual == step(prefix+(x,))
            attempts[0] += 1
            good = following[0] == following[1]
            assert good == (actual is not None)
            if good:
                assert actual == (output+(3-following[1],), following[1])
            guard_vector.append(int(good))
            _, A, B, C = phi(memory)
            expected_signed = ((1, C, A, A), (1, -B, A, A),
                               (1, -A, -C, C), (1, -A, B, -B))[x]
            assert phi(following) == expected_signed
            assert (1+phi(following)[2])//2 == int(good)
            rows.append({"memory": memory, "symbol": x, "following": following,
                         "bulk_output": y, "success": good,
                         "scalar": following[1] if good else None,
                         "following_signed_vector": expected_signed})
        u, v, p = memory
        assert guard_vector == [1-u, 1-u, u ^ v ^ p, 1 ^ u ^ v]
        vectors[memory] = guard_vector
    assert len({tuple(v) for v in vectors.values()}) == 8
    distinctions = []
    for a, b in combinations(MEMORIES, 2):
        x = next(x for x in range(4) if vectors[a][x] != vectors[b][x])
        distinctions.append({"first": a, "second": b, "distinguishing_symbol": x})
    return {"legal_prefix_witnesses": witnesses, "transitions": rows,
            "guard_vectors": [{"memory": q, "vector": vectors[q]} for q in MEMORIES],
            "all_28_pairs_distinguished": distinctions,
            "deterministic_cell_scan_needs_eight_states": True,
            "arbitrary_linear_representations_need_eight_dimensions": False,
            "four_dimensional_signed_guard_representation_verified": True}


def exact_controls(oracle, attempts):
    rows = []
    for word, wanted in (("200", ("2132", 1)), ("220", ("2103", 0)),
                         ("202", ("2132", 1)), ("222", None),
                         ("2", None), ("3", ("32", 1)),
                         ("32", ("303", 0)), ("303", None)):
        w = tuple(map(int, word))
        result = oracle_step(w, oracle)
        assert result == step(w)
        attempts[0] += 1
        actual = None if result is None else (text(result[0]), result[1])
        assert actual == wanted
        emitted, memory = bulk(w)
        rows.append({"original": word, "bulk_output": text(emitted),
                     "terminal_memory": memory, "result": actual})
    assert bulk((2, 0))[0] == bulk((2, 2))[0] == (2, 1)
    assert bulk((2, 0))[1] == (0, 1, 0)
    assert bulk((2, 2))[1] == (0, 1, 1)
    # A genuine scalar0 successful update has spatial low outputs1,0.
    assert bulk((3, 2))[0] == (3, 0)
    return rows


def main():
    started = time.monotonic()
    oracle, attempts = load_oracle(), [0]
    proposed = proposed_machine()
    memories = memory_certificate(oracle, attempts)
    controls = exact_controls(oracle, attempts)
    assert time.monotonic()-started < 10, "Incomplete: wall cap"
    sources = (Path(__file__), HERE / "aperiodic_mortality_audit.py",
               HERE / "lower_multiplicity_certificate.py", HERE / "panel/cert33.py")
    result = {
        "schema": "rule30.temporal-operator-audit.v1", "complete": True,
        "scope": {"proposed_matrix_arithmetic_verified": True,
                  "two_actual_scan_bits_suffice_refuted": True,
                  "synchronization_fixes_frontier_length_refuted": True,
                  "exact_temporal_operators_are_rectangular": True,
                  "unrestricted_mortality_proved": False, "period_two_excluded": False},
        "proposed_four_state_machine": proposed,
        "actual_scan_memory_certificate": memories,
        "independently_checked_controls": controls,
        "synchronized_original_length_one_path": ["3", "32", "303", "failure"],
        "operator_definition": {
            "source_basis": "legal length-L words, cardinality2^(2L-1)",
            "target_basis": "legal length-(L+1) words, cardinality2^(2L+1)",
            "entry": "U_L^(s)[w,z]=1 iff the actual guarded update of w is(z,s)",
            "chronological_product": "U_r^(a1) U_(r+1)^(a2) ... U_(r+N-1)^(aN)",
            "zero_for_all_scalars_at_fixed_r": "Equivalent to mortality for all original length-r frontiers, not proved here",
        },
        "independent_oracle_checked_attempts": attempts[0],
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "exact_scan_transitions": len(memories["transitions"]),
                      "distinguished_memory_pairs": 28,
                      "independent_oracle_checked_attempts": attempts[0],
                      "unrestricted_mortality_proved": False,
                      "seconds": round(time.monotonic()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
