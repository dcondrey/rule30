"""Bounded SAT synthesis of binary block embeddings of Rule 90/150 in Rule 30.

Two distinct b-bit words E0,E1 must satisfy, for all eight macro triples,
F30**b(Ea Eb Ec)'s central b output cells == E_(a XOR c), or E_(a XOR b XOR c)
when the explicitly selected target is Rule 150.
SAT plus independent scalar replay proves this finite embedding identity.
UNSAT is bounded and solver-reported unless separately proof checked.
The first case exceeding --timeout stops the scan, without extrapolation.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import multiprocessing as mp
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'ladder'))
from ladder import FWD


class CNF:
    def __init__(self):
        self.nvars = 0
        self.clauses = []
        self.gates = {}

    def variable(self):
        self.nvars += 1
        return self.nvars

    def add(self, clause):
        values = set(clause)
        if any(-v in values for v in values):
            return
        self.clauses.append(sorted(values, key=lambda v: (abs(v), v)))

    def rule30(self, a, b, c):
        key = (a, min(b, c), max(b, c))
        if key in self.gates:
            return self.gates[key]
        d = self.variable()
        self.gates[key] = d
        for av, bv, cv in itertools.product((0, 1), repeat=3):
            output = av ^ (bv | cv)
            assert output == FWD[30](av, bv, cv)
            # Exclude precisely the wrong output for this input assignment.
            self.add([(-a if av else a), (-b if bv else b),
                      (-c if cv else c), (d if output else -d)])
        return d

    def equivalent(self, a, b):
        self.add([-a, b])
        self.add([a, -b])


def build(width, fixed_zero=None, critical_zero=False, macro_rule=90):
    cnf = CNF()
    codes = [[cnf.variable() for _ in range(width)] for _ in range(2)]
    if fixed_zero is not None:
        assert len(fixed_zero) == width
        for variable, value in zip(codes[0], fixed_zero):
            cnf.add([variable if value == '1' else -variable])
    if critical_zero:
        # Normalized embedding subcase: the first code bits differ. The
        # right-macro discrepancy must then travel left at full speed b.
        cnf.add([codes[0][0], codes[1][0]])
        cnf.add([-codes[0][0], -codes[1][0]])
    differences = []
    for a, b in zip(*codes):
        d = cnf.variable()
        differences.append(d)
        for av, bv in itertools.product((0, 1), repeat=2):
            output = av ^ bv
            cnf.add([(-a if av else a), (-b if bv else b), (d if output else -d)])
    cnf.add(differences)
    for a, b, c in itertools.product((0, 1), repeat=3):
        row = codes[a] + codes[b] + codes[c]
        for t in range(width):
            if critical_zero:
                cnf.add([-row[2*width-1-2*t]])
            row = [cnf.rule30(*row[i:i+3]) for i in range(len(row)-2)]
        assert len(row) == width
        target_bit = (a ^ c) if macro_rule == 90 else (a ^ b ^ c)
        for actual, target in zip(row, codes[target_bit]):
            cnf.equivalent(actual, target)
    return cnf, codes


def replay(codes, macro_rule=90):
    width = len(codes[0])
    assert codes[0] != codes[1]
    cells = 0
    for a, b, c in itertools.product((0, 1), repeat=3):
        row = list(codes[a] + codes[b] + codes[c])
        for _ in range(width):
            row = [FWD[30](*row[i:i+3]) for i in range(len(row)-2)]
            cells += len(row)
        target_bit = (a ^ c) if macro_rule == 90 else (a ^ b ^ c)
        assert tuple(row) == codes[target_bit]
    phase_rows = []
    for a in (0, 1):
        centre_macro = 0 if macro_rule == 90 else 1
        row = list(codes[a] + codes[centre_macro] + codes[a])
        phases = []
        for t in range(width):
            # Include the physical right neighbour of the last centre offset.
            phases.append(row[width-t:2*width-t+1])
            row = [FWD[30](*row[i:i+3]) for i in range(len(row)-2)]
        phase_rows.append(phases)
    channels = []
    for j in range(width):
        centre = [phase_rows[0][t][j] for t in range(width)]
        if any(phase_rows[1][t][j] != centre[t] for t in range(width)):
            continue
        separating = []
        for t, value in enumerate(centre):
            if value == 0 and phase_rows[0][t][j+1] != phase_rows[1][t][j+1]:
                separating.append({'phase': t,
                                   'right_when_a0': phase_rows[0][t][j+1],
                                   'right_when_a1': phase_rows[1][t][j+1]})
        channels.append({'centre_offset': j, 'periodic_centre_word': centre,
                         'zero_phase_neighbour_separators': separating})
    return {'macro_triples_replayed': 8, 'frozen_FWD_cells_replayed': cells,
            'phase_channels': channels}


def worker(width, solver_name, connection, fixed_zero=None, critical_zero=False, macro_rule=90):
    started = time.monotonic()
    cnf, codes = build(width, fixed_zero, critical_zero, macro_rule)
    with Solver(name=solver_name, bootstrap_with=cnf.clauses) as solver:
        sat = solver.solve()
        out = {'width': width, 'solver': solver_name,
               'macro_rule': macro_rule,
               'variables': cnf.nvars, 'clauses': len(cnf.clauses),
               'status': 'SAT' if sat else 'UNSAT',
               'proof_checked': False, 'seconds': time.monotonic()-started,
               'fixed_E0': fixed_zero, 'critical_zero_normalization': critical_zero,
               'solver_statistics': solver.accum_stats()}
        if sat:
            model = set(solver.get_model())
            words = [tuple(int(v in model) for v in code) for code in codes]
            out['codes'] = [''.join(map(str, code)) for code in words]
            out['independent_scalar_replay'] = replay(words, macro_rule)
        connection.send(out)
    connection.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=9)
    parser.add_argument('--stop', type=int, default=32)
    parser.add_argument('--timeout', type=float, default=60)
    parser.add_argument('--solver', default='cadical195')
    parser.add_argument('--macro-rule', type=int, choices=(90, 150), default=90)
    parser.add_argument('--fixed-zero', help='Fix the spatial E0 word, cell 0 first.')
    parser.add_argument('--critical-zero', action='store_true',
                        help='Normalize first code bits distinct and enforce the forced zero diagonal.')
    parser.add_argument('--out', type=Path, default=HERE / 'block_embed_sat.json')
    args = parser.parse_args()
    digest = hashlib.sha256((HERE.parent / 'ladder' / 'ladder.py').read_bytes()).hexdigest()
    assert digest == '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
    report = {'scope': f'binary width-b/time-b direct Rule{args.macro_rule} embedding only; bounded synthesis',
              'macro_rule': args.macro_rule,
              'frozen_ladder_sha256': digest,
              'stop_condition': 'first timeout or SAT instance',
              'fixed_E0': args.fixed_zero,
              'critical_zero_normalization': args.critical_zero,
              'per_case_timeout_seconds': args.timeout, 'results': []}
    context = mp.get_context('fork')
    for width in range(args.start, args.stop+1):
        receiving, sending = context.Pipe(duplex=False)
        process = context.Process(target=worker, args=(width, args.solver, sending,
                                                      args.fixed_zero, args.critical_zero,
                                                      args.macro_rule))
        process.start()
        sending.close()
        if receiving.poll(args.timeout):
            result = receiving.recv()
            process.join()
        else:
            process.terminate()
            process.join()
            result = {'width': width, 'status': 'TIMEOUT', 'solver': args.solver,
                      'timeout_seconds': args.timeout}
        receiving.close()
        report['results'].append(result)
        print(json.dumps(result), flush=True)
        args.out.write_text(json.dumps(report, indent=2) + '\n')
        if result['status'] != 'UNSAT':
            break


if __name__ == '__main__':
    main()
