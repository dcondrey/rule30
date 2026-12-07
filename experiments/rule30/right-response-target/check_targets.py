#!/usr/bin/env python3
"""Exact checks separating visible periodicity, seed synchronization and 0111 extinction.

This does not prove 0111 settling for Rule 30.  Certificate X/Y data come from
README.md ('Four-cell guarded families for the 0011- and 0001-driven Rule 30
half-line'), retrieved 2026-10-06. All local updates below use a lookup
truth table; the independent packed check uses the algebraic local formula.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Iterable


def step_table(y: int, boundary: int, rule: int) -> int:
    if y < 0 or boundary not in (0, 1) or not 0 <= rule <= 255:
        raise ValueError('Invalid state, boundary or rule')
    if rule & 1:
        raise ValueError('This finite integer representation requires f(000)=0')
    out = 0
    for j in range(y.bit_length() + 1):
        a = ((y >> (j-1)) & 1) if j else boundary
        b = (y >> j) & 1
        c = (y >> (j+1)) & 1
        out |= ((rule >> (4*a + 2*b + c)) & 1) << j
    return out


def step_packed(y: int, boundary: int, rule: int) -> int:
    left = (y << 1) | boundary
    if rule == 30:
        return left ^ (y | (y >> 1))
    if rule == 90:
        return left ^ (y >> 1)
    if rule == 210:
        return left ^ ((y >> 1) & ~y)
    raise ValueError('Unsupported control rule')


def evolve(y: int, drive: Iterable[int], rule: int = 30) -> tuple[int, list[int]]:
    samples = []
    for b in drive:
        samples.append(y & 1)
        a, c = step_table(y, b, rule), step_packed(y, b, rule)
        assert a == c
        y = a
    return y, samples


X = {core + (g << 10) for core, guards in {
    522: (0, 1, 2, 4, 6, 9, 10, 14),
    674: (0, 1, 4, 8, 9, 12, 13)
}.items() for g in guards}
Y = {core + (g << 9) for core, guards in {
    343: (0, 3, 6, 7, 8, 11, 14, 15),
    381: (0, 1, 2, 6, 7, 9, 10, 13, 14, 15)
}.items() for g in guards}


def main() -> None:
    closure_checks = {}
    for name, cert, width, samples in [('X', X, 14, [0,1]), ('Y', Y, 13, [1,1])]:
        count = 0
        for prefix in cert:
            for ext in range(16):
                final, trace = evolve(prefix + (ext << width), (0,0,1,1))
                assert final % (1 << width) in cert
                assert trace[:2] == samples
                count += 1
        closure_checks[name] = {'states': len(cert), 'width': width,
                                'all_four_bit_exteriors_checked': count,
                                'visible_zero_phase_samples': samples}
    entry0, _ = evolve(0, (0,0,1,1)*3)
    entry1, _ = evolve(1, (0,0,1,1)*2)
    assert entry0 == 522 and entry0 in X
    assert entry1 == 381 and entry1 in Y
    # Four updates at the first site require only the first five initial cells.
    trigger_checks = []
    for y in range(32):
        g30, _ = evolve(y, (0,1,1,1), 30)
        g210, _ = evolve(y, (0,1,1,1), 210)
        g90, _ = evolve(y, (0,1,1,1), 90)
        assert (g30 & 1) == int(y % 32 in (8,16,24))
        assert (g210 & 1) == 1
        assert (g90 & 1) == (((y>>2) ^ (y>>4)) & 1)
        trigger_checks.append([y,g30&1,g210&1,g90&1])
    # Two consecutive boundary ones force Rule 210's first site to one.
    for y in range(8):
        final, _ = evolve(y, (1,1), 210)
        assert final & 1
    # Replay exact first-return examples from the existing bare-wall note.
    witnesses = []
    for h, tau, target in ((8,2,2128), (56,3,242872)):
        y = h
        orbit = [y]
        for k in range(1,tau+1):
            y, _ = evolve(y,(0,1,1,1))
            orbit.append(y)
            assert (y%32 in (8,16,24)) == (k == tau)
        assert y == target
        witnesses.append(orbit)
    out = {
        'scope': 'Exact finite local certificates plus stated closure inductions; no all-seed Rule 30 settling proof.',
        '0011_caps': closure_checks,
        '0011_entries': [{'seed':0,'time':12,'row':entry0,'cap':'X'},
                         {'seed':1,'time':8,'row':entry1,'cap':'Y'}],
        '0111_truth_table_inputs_checked_per_rule':32,
        'rule210_two_one_forcing_cases':8,
        'first_return_witnesses':witnesses,
    }
    path=Path(__file__).with_name('target_checks.json')
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__ == '__main__':
    main()
