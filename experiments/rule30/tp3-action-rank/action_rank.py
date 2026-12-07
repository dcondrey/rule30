#!/usr/bin/env python3
"""One running-action rank class; accept only an exact rational certificate."""
from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix, csr_matrix, vstack


ROOT = (0, 1, 1)
SECTION = ((0, 2), (2, 0), (2, 1))
PREFIX = ((2, 0, 0), (2, 0, 2))
BLOCK = (0, 7)
LANGUAGE = ((1, 1, 2), (1, -1, 2), (1, 1, 3), (-1, 1, 3))


def action(a: int, q: int) -> tuple[int, int]:
    out = 0
    for j in range(3):
        bit = (q >> j) & 1
        out |= (bit ^ ROOT[a]) << j
        a = SECTION[a][bit]
    return out, a


ACTION = tuple(tuple(action(a, q) for q in range(8)) for a in range(3))


def prefix_path(word: tuple[int, ...], branch: int):
    s, q = 0, BLOCK[branch]
    edges = []
    for a in word:
        edges.append((s, q, a))
        s, q = LANGUAGE[s][a], ACTION[a][q][0]
        assert s >= 0
    return s, q, edges


def case_graph(prior: int, first: int, second: int):
    sin, _qin, in_edges = prefix_path(PREFIX[prior], first)
    sout, q2, out_edges = prefix_path(PREFIX[first], second)
    q1 = BLOCK[first]
    for a in PREFIX[prior]:
        q1, emitted = ACTION[a][q1]
        out_edges.append((sout, q2, emitted))
        sout, q2 = LANGUAGE[sout][emitted], ACTION[emitted][q2][0]
        assert sout >= 0
    start = (q1, q2, sin, sout)
    states, queue, edges = {start}, deque([start]), {}
    while queue:
        state = queue.popleft()
        q1, q2, sin, sout = state
        outgoing = []
        for a in range(3):
            ni = LANGUAGE[sin][a]
            if ni < 0:
                continue
            nq1, emitted = ACTION[a][q1]
            no = LANGUAGE[sout][emitted]
            if no < 0:
                continue
            nq2, _ = ACTION[emitted][q2]
            target = (nq1, nq2, ni, no)
            outgoing.append((target, a, emitted))
            if target not in states:
                states.add(target)
                queue.append(target)
        edges[state] = outgoing
    terminals = {s for s in states if s[0] == s[1] == 0}
    reverse = {s: [] for s in states}
    for s in states:
        for target, _, _ in edges[s]:
            reverse[target].append(s)
    useful, queue = set(terminals), deque(sorted(terminals))
    while queue:
        for s in reverse[queue.popleft()]:
            if s not in useful:
                useful.add(s)
                queue.append(s)
    assert start in useful
    return {
        'case': (prior, first, second), 'start': start,
        'states': sorted(useful), 'terminals': sorted(terminals & useful),
        'edges': {s: [(t, a, e) for t, a, e in edges[s] if t in useful]
                  for s in sorted(useful)},
        'input_prefix_edges': in_edges, 'output_prefix_edges': out_edges,
    }


class Model:
    def __init__(self):
        self.variables = []
        self.indices = {}
        self.rows = []
        self.rhs = []
        self.labels = []

    def var(self, key):
        if key not in self.indices:
            self.indices[key] = len(self.variables)
            self.variables.append(key)
        return self.indices[key]

    def row(self, terms, bound, label):
        d = {}
        for key, value in terms:
            j = self.var(key)
            d[j] = d.get(j, 0) + value
        self.rows.append({j: value for j, value in d.items() if value})
        self.rhs.append(bound)
        self.labels.append(label)

    def sparse(self):
        ii, jj, data = [], [], []
        for i, row in enumerate(self.rows):
            for j, value in row.items():
                ii.append(i)
                jj.append(j)
                data.append(value)
        return coo_matrix((data, (ii, jj)),
                          shape=(len(self.rows), len(self.variables))).tocsr()

    def digest(self):
        value = {'variables': self.variables,
                 'rows': [sorted(r.items()) for r in self.rows], 'rhs': self.rhs}
        return hashlib.sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def make_model():
    model = Model()
    graphs = [case_graph(*case) for case in product(range(2), repeat=3)]
    for graph in graphs:
        case = graph['case']
        _, first, second = case
        terms = [(('constant', second), 1), (('constant', first), -1),
                 (('potential', case, graph['start']), -1)]
        terms += [(('weight', second, *e), 1) for e in graph['output_prefix_edges']]
        terms += [(('weight', first, *e), -1) for e in graph['input_prefix_edges']]
        model.row(terms, 0, ('initial', case))
        for s in graph['states']:
            q1, q2, sin, sout = s
            for target, a, e in graph['edges'][s]:
                model.row([
                    (('potential', case, s), 1),
                    (('potential', case, target), -1),
                    (('weight', second, sout, q2, e), 1),
                    (('weight', first, sin, q1, a), -1),
                ], 0, ('edge', case, s, target, a, e))
        for s in graph['terminals']:
            model.row([
                (('potential', case, s), 1),
                (('terminal', second, s[3]), 1),
                (('terminal', first, s[2]), -1),
            ], -1, ('terminal', case, s))
    # All rank terms are nonnegative; graph potentials are unrestricted.
    for key in tuple(model.variables):
        if key[0] != 'potential':
            model.row([(key, -1)], 0, ('nonnegative', key))
    return model, graphs


def exact_feasible(model, values):
    assert all(sum(Fraction(c)*values[j] for j, c in row.items()) <= b
               for row, b in zip(model.rows, model.rhs))


def exact_farkas(model, witness):
    total = [Fraction(0)]*len(model.variables)
    bound = Fraction(0)
    for i, weight in witness:
        assert 0 <= i < len(model.rows) and weight > 0
        for j, coefficient in model.rows[i].items():
            total[j] += weight*coefficient
        bound += weight*model.rhs[i]
    assert all(value == 0 for value in total)
    assert bound < 0
    return bound


def solve(model):
    A = model.sparse()
    b = np.asarray(model.rhs, dtype=float)
    primal = linprog(np.zeros(A.shape[1]), A_ub=A, b_ub=b,
                     bounds=[(None, None)]*A.shape[1], method='highs')
    if primal.success:
        values = [Fraction(float(x)).limit_denominator(10**6) for x in primal.x]
        exact_feasible(model, values)
        return {'status': 'exact_feasible', 'values': [str(x) for x in values]}
    if primal.status != 2:
        raise RuntimeError(f'Unresolved primal status: {primal.status}: {primal.message}')
    # y>=0, A^T y=0, b^T y=-1 is an exact infeasibility witness once checked.
    eq = vstack([A.transpose(), csr_matrix(b.reshape(1, -1))], format='csr')
    target = np.zeros(A.shape[1]+1)
    target[-1] = -1
    dual = linprog(np.ones(A.shape[0]), A_eq=eq, b_eq=target,
                   bounds=(0, None), method='highs')
    if not dual.success:
        raise RuntimeError(f'No Farkas witness: {dual.status}: {dual.message}')
    witness = [(i, Fraction(float(x)).limit_denominator(10**6))
               for i, x in enumerate(dual.x) if abs(x) > 1e-8]
    assert all(weight > 0 for _, weight in witness)
    bound = exact_farkas(model, witness)
    return {'status': 'exact_infeasible', 'bound': str(bound),
            'witness': [{'row': i, 'weight': str(w), 'label': model.labels[i]}
                        for i, w in witness]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--verify', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    model, graphs = make_model()
    # This is the newly used section/output identity, not a trajectory test.
    assert all(section == (0 if q < 2 else 1 if q < 4 else 2)
               for row in ACTION for q, section in row)
    if args.verify:
        result = json.loads(args.verify.read_text())
        assert result['model_sha256'] == model.digest()
        if result['status'] == 'exact_infeasible':
            bound = exact_farkas(model, [(r['row'], Fraction(r['weight']))
                                        for r in result['witness']])
            assert str(bound) == result['bound']
        else:
            assert result['status'] == 'exact_feasible'
            exact_feasible(model, list(map(Fraction, result['values'])))
        print(json.dumps({'verified': result['status'], 'model_sha256': model.digest()}))
        return
    if not args.output:
        parser.error('--output or --verify is required')
    result = solve(model)
    result.update({
        'variables': len(model.variables), 'inequalities': len(model.rows),
        'useful_states_per_case': [len(g['states']) for g in graphs],
        'model_sha256': model.digest(),
        'source_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'scope': 'The single nonnegative additive rank using branch, residual-language state, and running three-bit action; no mortality or prize claim without a feasible rank.',
    })
    args.output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k not in ['values', 'witness']}))
    if 'witness' in result:
        print('Nonzero Farkas rows:', len(result['witness']))


if __name__ == '__main__':
    main()
