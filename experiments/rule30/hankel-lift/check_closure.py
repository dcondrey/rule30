#!/usr/bin/env python3
"""Independent finite checks of a failed Rule 30 recurrence-closure proof.
The certified cycle is an infinite spatially periodic configuration, not a
finite seed and not a counterexample to singleton P1. Standard library only.
"""
import json
from pathlib import Path


def cell(a, b, c):
    return (30 >> (4*a + 2*b + c)) & 1


def step_by_table(row, width):
    return sum(cell((row >> ((j-1) % width)) & 1,
                    (row >> j) & 1,
                    (row >> ((j+1) % width)) & 1) << j
               for j in range(width))


def gf2_rank(rows):
    pivots = {}
    for row in rows:
        v = sum(bit << j for j, bit in enumerate(row))
        while v:
            p = v.bit_length() - 1
            if p not in pivots:
                pivots[p] = v
                break
            v ^= pivots[p]
    return len(pivots)


def main():
    cycle = [1, 67, 100, 63]
    for t, row in enumerate(cycle):
        assert step_by_table(row, 7) == cycle[(t+1) % 4]
    left = [(row >> 0) & 1 for row in cycle]
    center = [(row >> 1) & 1 for row in cycle]
    right = [(row >> 2) & 1 for row in cycle]
    source = [c*r for c, r in zip(center, right)]
    for t in range(4):
        assert center[(t+2) % 4] == center[t]
        dleft = left[t] ^ left[(t+2) % 4]
        dright = right[t] ^ right[(t+2) % 4]
        assert dleft == (1 ^ center[t]) * dright
    assert center == [0, 1, 0, 1]
    assert source == [0, 0, 0, 1]
    assert gf2_rank([[center[(i+j) % 4] for j in range(8)] for i in range(8)]) == 2
    assert gf2_rank([[source[(i+j) % 4] for j in range(8)] for i in range(8)]) == 4
    checks = 0
    for a in range(2):
        for b in range(2):
            for c in range(2):
                for aa in range(2):
                    for bb in range(2):
                        for cc in range(2):
                            dl, dm, dr = a^aa, b^bb, c^cc
                            residual = b*c ^ bb*cc
                            assert cell(a,b,c)^cell(aa,bb,cc) == dl^dm^dr^residual
                            checks += 1
    result = dict(status='PASS', scope='Closure obstruction, not P1 proof or counterexample',
                  spatial_period=7, temporal_cycle=cycle, center=center, right=right,
                  left=left, nonlinear_source=source, center_hankel_rank=2,
                  source_hankel_rank=4, local_difference_checks=checks)
    dest = Path(__file__).with_name('closure_results.json')
    dest.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
