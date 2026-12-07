"""Universal-prefix preservation at every cut of four frozen torus witnesses.

For N >= 2T, only the last 2T initial prefix cells can affect whether the
last T output cells depend on the exterior after T steps. These local
windows repeat with the torus spatial period. Smaller prefixes are tested
directly. This settles this cylinder construction on these four rows only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'ladder-rung2'),
                str(HERE.parent / 'ladder'),
                str(HERE.parent / 'p1-period2-invariant')]
from torus import build_torus, verify_torus, word_to_int
from ladder import FWD as LADDER_FWD
from controls import rule90_control
from right_trace_forbidden import numeric_rho
from prefix_blockers import packed_step, word

WITNESSES = [(4, 7, '1100'), (6, 84, '110100'),
             (10, 155, '1101000100'), (14, 728, '11001101000100')]


def test_prefix(prefix, T, keep):
    width = len(prefix)
    initial = sum(b << i for i, b in enumerate(prefix))
    tails = np.arange(1 << T, dtype=np.uint64)
    rows = np.uint64(initial) | (tails << np.uint64(width))
    for t in range(T):
        rows = packed_step(rows, t % 2, width + T - t, 30)
    got = rows >> np.uint64(width - keep)
    expected = initial >> (width - keep)
    bad = np.flatnonzero(got != expected)
    if not len(bad):
        return {'safe': True}
    tail = int(bad[0])
    # Independent scalar replay of each retained failure witness.
    row = list(prefix) + [(tail >> i) & 1 for i in range(T)]
    for t in range(T):
        values = [t % 2] + row
        row = [values[i] ^ (values[i+1] | values[i+2])
               for i in range(len(row)-1)]
    assert ''.join(map(str, row[-keep:])) == word(int(got[tail]), keep)
    return {'safe': False, 'tail': word(tail, T),
            'got': word(int(got[tail]), keep), 'expected': word(expected, keep)}


def full_blocker(initial, size, T, V, safe_residues):
    if not safe_residues:
        return None
    N = min(r if r >= 2*T else r + ((2*T-r+size-1)//size)*size
            for r in safe_residues)
    prefix = [initial[x % size] for x in range(1, N+1)]
    prefix_integer = sum(b << i for i, b in enumerate(prefix))
    # Arbitrary-width Python integers are independent of the numpy local-window
    # computation; retain the entire N-bit prefix at the end of every cone.
    for tail in range(1 << T):
        row = prefix_integer | (tail << N)
        width = N+T
        trace = []
        for t in range(T):
            trace.append(row & 1)
            row = (((row << 1) | (t % 2)) ^ (row | (row >> 1))) & ((1 << (width-1))-1)
            width -= 1
        assert row == prefix_integer, (N, T, tail)
        assert ''.join(map(str, trace)) == V
    frozen_replays = []
    length = 4096
    rho = V[::2]
    for name, tail in [('zero_tail', 0), ('64_ones_then_zeros', (1 << 64)-1),
                       ('64_alternating_bits_then_zeros', sum((i % 2) << i for i in range(64)))]:
        observed = numeric_rho(prefix_integer | (tail << N), length)
        expected = (rho * ((length + len(rho)-1)//len(rho)))[:length]
        assert observed == expected
        frozen_replays.append({'tail': name, 'rho_samples': length, 'mismatches': 0})
    return {'width': N, 'prefix_x1_to_xN': ''.join(map(str, prefix)),
            'block_time': T, 'initial_tails_exhausted': 1 << T,
            'full_prefix_return_mismatches': 0, 'trace_mismatches': 0,
            'r_trace': V, 'r_on_c_zero_phases': V[::2],
            'unmodified_numeric_rho_replays': frozen_replays,
            'scope': 'invariant cylinder; periodic neighbour, not an R1 counterexample'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, default=HERE / 'torus_prefix_cuts.json')
    args = parser.parse_args()
    original_hashes = json.loads((HERE.parent / 'ladder-rung2' /
                                 'periodic-neighbor-results.json').read_text())['source_sha256']
    actual_hashes = {}
    for relative, expected in original_hashes.items():
        actual = hashlib.sha256((HERE.parent / relative).read_bytes()).hexdigest()
        assert actual == expected, relative
        actual_hashes[relative] = actual
    control = rule90_control(10)
    assert all(r['L90_bijective'] and r['torus_ok'] and r['max_col_m1_period'] == r['T']
               for r in control)
    report = {'scope': 'universal preservation after exactly T steps on four named torus rows',
              'frozen_source_sha256': actual_hashes,
              'unmodified_rule90_control': control, 'witnesses': []}
    for T, space, V in WITNESSES:
        size, columns = build_torus(word_to_int('01' * (T//2)), word_to_int(V), T, 30)
        assert size == space and verify_torus(columns, size, T, 30)[0]
        initial = [columns[x] & 1 for x in range(size)]
        # Independently verify the entire torus through ordinary cyclic rows.
        row = initial[:]
        for t in range(T):
            assert row == [(columns[x] >> t) & 1 for x in range(size)]
            for x in range(size):
                expected = (columns[x] >> ((t+1) % T)) & 1
                assert LADDER_FWD[30](row[(x-1) % size], row[x], row[(x+1) % size]) == expected
            row = [row[(x-1) % size] ^ (row[x] | row[(x+1) % size])
                   for x in range(size)]
        assert row == initial
        small = []
        for N in range(1, 2*T):
            prefix = [initial[x % size] for x in range(1, N+1)]
            small.append({'N': N, **test_prefix(prefix, T, N)})
        cuts = []
        for residue in range(size):
            prefix = [initial[x % size] for x in range(residue-2*T+1, residue+1)]
            cuts.append({'cut_residue': residue, **test_prefix(prefix, T, T)})
        result = {'T': T, 'space': size, 'V': V,
                  'torus_forward_cells_checked_twice': T*size,
                  'unmodified_ladder_FWD_cells_checked': T*size,
                  'initial_row': ''.join(map(str, initial)),
                  'small_prefixes': small, 'periodic_cuts': cuts,
                  'safe_small_prefixes': [c['N'] for c in small if c['safe']],
                  'safe_cut_residues': [c['cut_residue'] for c in cuts if c['safe']],
                  'initial_tail_assignments': (len(small)+len(cuts)) * (1 << T)}
        result['full_blocker'] = full_blocker(initial, size, T, V, result['safe_cut_residues'])
        report['witnesses'].append(result)
        print(json.dumps({k: v for k, v in result.items()
                          if k not in ('initial_row', 'small_prefixes', 'periodic_cuts')}), flush=True)
    args.out.write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
