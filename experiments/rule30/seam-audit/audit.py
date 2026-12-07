"""Bounded seam replays and regression witnesses; does not edit prior artifacts."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import types
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.path[:0] = [
    str(BASE / p)
    for p in (
        "gap3-impossibility",
        "family-seam",
        "p1-period2-invariant",
        "image-dfa",
        "ladder-rung3",
    )
]
import binary_wedge_high_elimination as high
import gap3_probe
import image_dfa
import logic_audit
import rotated_peel_identity as peel
import rung1
import strip_sets
import verify_strip


def cases(module):
    # A reachable cycle made exclusively of cross edges in the BFS tree:
    # 1 -> 3,5; 3 -> 7; 5 -> 7; 7 -> 5.
    graph = {(1, 1): 3, (1, 2): 5, (3, 1): 7, (5, 1): 7, (7, 1): 5}

    def image(rows, word, width, rule):
        target = graph.get((int(rows[0]), len(word) - 1))
        return np.array([] if target is None else [target], dtype=np.uint32)

    with patch.object(module.ss, "block", image):
        cross = module.explore(np.array([1], dtype=np.uint32), 3, 30, depth_cap=20)
    stable, _ = strip_sets.fixed_point(8, "01")
    depth = module.explore(stable, 8, 30, depth_cap=0)
    return {"cross_edge_cycle": cross, "depth_zero_nonempty": depth}


def main():
    path = BASE / "gap3-impossibility/gap3_probe.py"
    old = subprocess.check_output(
        [
            "git",
            "show",
            "76f3dc4:13-rule30/experiments/rule30/gap3-impossibility/gap3_probe.py",
        ],
        text=True,
    )
    baseline = types.ModuleType("baseline_gap3")
    baseline.__file__ = str(path)
    exec(compile(old, str(path), "exec"), baseline.__dict__)  # noqa: S102 - exact trusted repository commit under audit
    before, after = cases(baseline), cases(gap3_probe)
    assert before["cross_edge_cycle"]["verdict"] == "extinct"
    assert before["depth_zero_nonempty"]["verdict"] == "extinct"
    assert after["cross_edge_cycle"]["verdict"] == "cycle"
    assert after["depth_zero_nonempty"]["verdict"] == "depth_cap"
    out = {
        "baseline_commit": "76f3dc4",
        "baseline_gap3_sha256": hashlib.sha256(old.encode()).hexdigest(),
        "search_regressions": {"before": before, "after": after},
    }
    width = 20
    transitions = verify_strip.tables(width, 30)
    rows, counts = verify_strip.fixed(width, "001", transitions)
    expected = np.loadtxt(BASE / "family-seam/strip-w20-r30-sinf.txt", dtype=np.uint32)
    assert np.array_equal(rows, expected)
    current = verify_strip.image(rows, "0000100001", transitions)
    after_counts = [len(current)]
    for _ in range(6):
        current = verify_strip.image(current, "001", transitions)
        after_counts.append(len(current))
    assert not len(current)
    word = "1" + "001" * 9 + "00001" * 2 + "001" * 6
    embeddings = []
    for k in (7, 8, 9, 18, 100):
        period = "00001" * 2 + "001" * (k + 2)
        offset = len(period) - 28
        assert (period * 4)[offset : offset + len(word)] == word
        embeddings.append({"k": k, "offset": offset, "length": len(word)})
    # Uniform arithmetic: k>=7 => m=k+2>=9; preceding nine and following
    # six gap-2 blocks exist around every recurring 4,4 seam.
    out["family_seam"] = {
        "counts": counts,
        "excursion_return": after_counts,
        "embeddings": embeddings,
    }
    out["peel"] = {
        "identity_cases": peel.rotated_identity_control(7),
        "triangular_cases": peel.triangular_bijection_control(5),
        "last_nonzero_row": peel.finite_support_control(),
    }
    out["high_elimination"] = {
        "affine_cases": high.affine_controls(4),
        "source_cases": high.elimination_controls(6),
        "final_cell_witness": high.sharp_counterexample_control(),
    }
    # Exact image membership equality at every tested output length,
    # including the n=7 -> length-8 boundary skipped in the existing test.
    automaton = image_dfa.image(image_dfa.legal_states())
    image_rows = []
    import itertools

    for n in range(1, 8):
        expected = set()
        for first in (2, 3):
            for rest in itertools.product(range(4), repeat=n - 1):
                result = image_dfa.macro((first,) + rest)
                if result is not None:
                    expected.add(result)
        actual = set(automaton.words_of_length(n + 1))
        assert expected == actual
        image_rows.append(
            {"seed_length": n, "output_length": n + 1, "exact_count": len(actual)}
        )
    out["image_dfa_terminal_append"] = image_rows
    # Uniform recurrence certificate, not a finite numerical extrapolation:
    # Cayley-Hamilton makes d consecutive zero moments sufficient in a
    # d-dimensional exact integer linear representation.
    dimension = len(automaton.delta)
    matrix = [[0] * dimension for _ in range(dimension)]
    for i, row in enumerate(automaton.delta):
        for j in row:
            matrix[i][j] += 1

    def multiply(vector):
        return [sum(a * b for a, b in zip(row, vector)) for row in matrix]

    powers = [list(map(int, automaton.acc))]
    for _ in range(5):
        powers.append(multiply(powers[-1]))
    vector = [
        powers[5][i] - powers[4][i] - 3 * powers[3][i] - powers[2][i]
        for i in range(dimension)
    ]
    moments = []
    for _ in range(dimension):
        moments.append(vector[automaton.start])
        vector = multiply(vector)
    assert moments == [0] * dimension
    assert automaton.count_by_length(4)[2:5] == [1, 1, 4]
    out["image_recurrence_uniform_certificate"] = {
        "dimension": dimension,
        "transition_matrix": matrix,
        "start": automaton.start,
        "accepting": list(map(int, automaton.acc)),
        "annihilating_polynomial": [-1, -3, -1, 1],
        "startup_shift": 2,
        "zero_moments": moments,
        "conclusion": "a(q+3)=a(q+2)+3*a(q+1)+a(q), q>=1; a(1..3)=(1,1,4)",
    }
    assert all(
        rung1.pin_ok(a, logic_audit.bridge(a, b), 30)
        and rung1.pin_ok(logic_audit.bridge(a, b), b, 30)
        for a in range(4)
        for b in range(4)
    )
    out["rung3_bridge"] = {"all_letter_pairs": 16, "both_junctions_checked": True}
    frozen = json.loads((BASE / "family-seam/frozen-sha256.json").read_text())
    root = HERE.parents[2]
    for relative, wanted in frozen.items():
        assert hashlib.sha256((root / relative).read_bytes()).hexdigest() == wanted, (
            relative
        )
    out["frozen_sources"] = frozen
    (HERE / "results.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
