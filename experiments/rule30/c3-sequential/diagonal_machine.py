"""Exact finite diagonal comparator, plus independent source-kernel controls."""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "p1-period2-invariant"))
from constant_tail_ordered_matching import forced_trace as scalar_trace
from constant_tail_zero_prefix_bitsliced import zero_prefix_bitsliced_graph
from rule90_control_on_c3 import (
    Rule,
    calibrate,
    compose,
    forced_trace,
    invert,
    rule30_carry,
    rule90_carry,
)


def main():
    r30 = Rule("rule30", rule30_carry)
    convention = calibrate(r30, 4)
    assert convention == (True, True)
    identity = tuple(range(4))
    group = {identity}
    while True:
        more = group | {compose(r30.local(a), h) for a in range(4) for h in group}
        if more == group:
            break
        group = more
    group = sorted(group)
    index = {g: i for i, g in enumerate(group)}
    alphabet = list(itertools.product(range(4), repeat=2))
    delta = [
        [
            index[compose(r30.local(b), compose(h, invert(r30.local(a))))]
            for a, b in alphabet
        ]
        for h in group
    ]
    output = [h != identity for h in group]
    classes = list(map(int, output))
    while True:
        signatures = [
            (classes[i], tuple(classes[j] for j in row)) for i, row in enumerate(delta)
        ]
        table = {s: i for i, s in enumerate(sorted(set(signatures)))}
        new = [table[s] for s in signatures]
        if len(set(new)) == len(set(classes)):
            break
        classes = new
    reachable = {index[identity]}
    while True:
        more = reachable | {j for i in reachable for j in delta[i]}
        if more == reachable:
            break
        reachable = more
    assert len(group) == len(reachable) == len(set(new)) == 8
    # Pair-state comparison and relative-state update agree for every pair
    # of affine maps and every input pair, including the equality boundary.
    local_checks = 0
    for a, b in itertools.product(group, repeat=2):
        relative = compose(b, invert(a))
        for x, y in alphabet:
            aa, bb = compose(r30.local(x), a), compose(r30.local(y), b)
            expected = compose(bb, invert(aa))
            got = group[delta[index[relative]][alphabet.index((x, y))]]
            assert got == expected and (got != identity) == (aa != bb)
            local_checks += 1
    # Kernel-level Rule 90 comparison, not a claim about its endpoint language.
    r90 = Rule("rule90", rule90_carry)
    rule90_rows = 0
    for n in range(1, 6):
        expected = {}
        for word in itertools.product((1, 2), repeat=n):
            for tail in (2, 3):
                maps = [
                    forced_trace(r90, (0,) * k + word[k:], tail, *convention)[1]
                    for k in range(n + 1)
                ]
                for j in range(2 * n):
                    edges = tuple(maps[k][j] != maps[k + 1][j] for k in range(n))
                    key = (tail, j)
                    if key in expected:
                        assert expected[key] == edges
                    expected[key] = edges
                    rule90_rows += 1
    witness = zero_prefix_bitsliced_graph(tuple(map(int, "21212122")), 2)
    assert witness[0][2] == {1, 2, 3, 5, 6, 7}
    # Recheck the long H predicate on a complete independent-bit HC subcube.
    long = []
    for x, y in itertools.product((0, 1), repeat=2):
        word = (2,) * 49 + (1 if x else 2, 2, 1 if y else 2)
        maps = []
        for k in range(49, 53):
            _, steps = scalar_trace((0,) * k + word[k:], 3)
            maps.append(steps[49].affine)
        value = int(any(a != b for a, b in itertools.pairwise(maps)))
        assert value == 1 - (x & y)
        long.append({"z49": x, "z51": y, "H49": value})
    out = {
        "diagonal_comparator_states": 8,
        "minimal_states": 8,
        "alphabet": alphabet,
        "states": group,
        "transitions": delta,
        "initial": index[identity],
        "output": output,
        "pair_update_checks": local_checks,
        "rule30_calibration_through": 4,
        "rule90_source_independent_row_checks": rule90_rows,
        "alpha_only_witness": {
            "word": "21212122",
            "tail": 2,
            "row": 2,
            "support": sorted(witness[0][2]),
        },
        "n52_hc_subcube": long,
        "limitation": "This machine reads a pair of already constructed dependency diagonals, not W.",
    }
    (HERE / "diagonal-machine.json").write_text(json.dumps(out, indent=2) + "\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in out.items()
                if k not in ("alphabet", "states", "transitions", "output")
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
