"""Verify the nonzero period-40 background and certify its embedding UNSAT.

The embedding CNF has E0=(11100000)^5 fixed, arbitrary E1 != E0, and all
eight Rule90 macro identities. No phase normalization or critical-zero
constraint is used in this refutation.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from pysat.solvers import Solver
from block_embed_sat import build, FWD

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'p1-period2-invariant'))
from verify_drup import parse_dimacs, check_proof


def main():
    def rotate_left(value, shift):
        return ((value << shift) | (value >> (8-shift))) & 255

    cycle = [7]
    value = 7
    for _ in range(5):
        value = rotate_left(value, 2) ^ (rotate_left(value, 1) | value)
        cycle.append(value)
    assert cycle == [7, 19, 123, 18, 126, 7]
    assert all((value & 128) == 0 for value in cycle)
    background = '11100000' * 5
    row = list(map(int, background))
    initial = row[:]
    for t in range(40):
        assert row[(-1-t) % 40] == 0
        row = [FWD[30](row[(i-1) % 40], row[i], row[(i+1) % 40])
               for i in range(40)]
    assert row == initial
    cnf, _ = build(40, fixed_zero=background, critical_zero=False)
    cnf_path = HERE / 'block_embed_clock40.cnf'
    proof_path = HERE / 'block_embed_clock40.drup'
    cnf_path.write_text(f'p cnf {cnf.nvars} {len(cnf.clauses)}\n' +
                        ''.join(' '.join(map(str, clause)) + ' 0\n' for clause in cnf.clauses))
    with Solver(name='glucose4', bootstrap_with=cnf.clauses, with_proof=True) as solver:
        assert not solver.solve()
        proof = solver.get_proof()
    proof_path.write_text('\n'.join(proof) + '\n')
    checked = check_proof(parse_dimacs(cnf_path), proof_path.read_text().splitlines())
    report = {'scope': 'one fixed background and width/time scale40; no global embedding exclusion',
              'background': background, 'K8_cycle': cycle,
              'critical_zero_positions_checked': 40, 'frozen_FWD_cells_checked': 1600,
              'variables': cnf.nvars, 'clauses': len(cnf.clauses),
              'normalization_constraints': False, 'critical_zero_constraints': False,
              'DRUP_check': checked,
              'cnf_sha256': hashlib.sha256(cnf_path.read_bytes()).hexdigest(),
              'drup_sha256': hashlib.sha256(proof_path.read_bytes()).hexdigest()}
    (HERE / 'block_embed_clock40_certificate.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
