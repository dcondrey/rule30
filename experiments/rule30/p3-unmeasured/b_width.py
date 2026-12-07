"""Part (b): resolution refutation width of the wrong-centre light-cone CNF.

Encoding (a4/a13 convention): one variable per cell of the diamond
D_n = {(t,x): |x| <= min(t, n-t)}; seed unit s(0,0); for each cell with t>=1
the full truth-table clause set over its in-diamond ESSENTIAL parents
(off-diamond parents lie outside the lone-seed light cone and are the constant
0); the unit asserting the wrong value of s(n,0).

For rules 30, 90, 150 and the constant-centre-column controls 128 and 160 this
script checks, per n:
  1. an explicit unit-resolution refutation, every step replayed, whose derived
     clauses have width <= arity (arity = number of essential parents);
  2. the apex lemma's premise: dropping the apex cell's clauses leaves a
     satisfiable formula (pysat), so every refutation uses an apex clause, whose
     width is arity+1;
  3. (n <= SAT_MAX) width-bounded saturation: closing the axioms under
     resolution with resolvent width <= arity-1 never produces the empty clause.
Writes b_width.json.
"""
from __future__ import annotations

import hashlib
import json
from itertools import product
from pathlib import Path

from pysat.solvers import Minisat22

HERE = Path(__file__).resolve().parent
RULES = (30, 90, 150, 128, 160)
NS = tuple(range(2, 17)) + (24, 32, 48, 64)
SAT_MAX = 8


def rule_fn(rule):
    return lambda l, c, r: (rule >> (4*l + 2*c + r)) & 1


def essential(rule):
    f = rule_fn(rule)
    ess = []
    for i in range(3):
        for bits in product((0, 1), repeat=3):
            flip = list(bits)
            flip[i] ^= 1
            if f(*bits) != f(*flip):
                ess.append(i)
                break
    return ess


def simulate(rule, n):
    f = rule_fn(rule)
    row = {0: 1}
    rows = [row]
    for t in range(1, n+1):
        row = {x: f(rows[-1].get(x-1, 0), rows[-1].get(x, 0), rows[-1].get(x+1, 0))
               for x in range(-t, t+1)}
        rows.append(row)
    return rows


def build(rule, n):
    f = rule_fn(rule)
    ess = essential(rule)
    cells = [(t, x) for t in range(n+1) for x in range(-min(t, n-t), min(t, n-t)+1)]
    var = {c: i+1 for i, c in enumerate(cells)}
    groups = {}
    for (t, x) in cells:
        if t == 0:
            groups[(t, x)] = [(var[(0, 0)],)]
            continue
        parents = [(t-1, x-1), (t-1, x), (t-1, x+1)]
        live = [i for i in ess if parents[i] in var]
        clauses = []
        for vals in product((0, 1), repeat=len(live)):
            full = [0, 0, 0]
            for i, v in zip(live, vals):
                full[i] = v
            out = f(*full)
            lits = [(-var[parents[i]] if v else var[parents[i]]) for i, v in zip(live, vals)]
            lits.append(var[(t, x)] if out else -var[(t, x)])
            clauses.append(tuple(sorted(lits, key=abs)))
        groups[(t, x)] = clauses
    truth = simulate(rule, n)
    centre = truth[n][0]
    wrong = (-var[(n, 0)],) if centre else (var[(n, 0)],)
    return cells, var, groups, wrong, truth, len(ess)


def resolve(a, b, pivot):
    assert pivot in a and -pivot in b
    return tuple(sorted(set(a) - {pivot} | set(b) - {-pivot}, key=abs))


def unit_refutation(cells, var, groups, wrong, truth):
    """Forward unit resolution in topological order, every step checked."""
    inv = {i: c for c, i in var.items()}
    unit = {}
    steps = 0
    max_derived = 0
    for (t, x) in cells:
        if t == 0:
            unit[(0, 0)] = groups[(0, 0)][0]
            continue
        v = truth[t].get(x, 0)
        target = var[(t, x)] if v else -var[(t, x)]
        # the firing clause: its body literals are all falsified by the true parents
        firing = [c for c in groups[(t, x)] if target in c and
                  all(l == target or unit_value(l, inv, truth) == 0 for l in c)]
        assert len(firing) == 1, (t, x)
        clause = firing[0]
        for lit in clause:
            if lit == target:
                continue
            # resolve away lit with the unit asserting -lit
            cell = inv[abs(lit)]
            u = unit[cell]
            assert u == (-lit,)
            clause = resolve(clause, u, lit) if lit in clause else clause
            steps += 1
            max_derived = max(max_derived, len(clause))
        assert clause == (target,)
        unit[(t, x)] = clause
    apex = unit[max(cells, key=lambda c: c[0])]
    final = resolve(apex, wrong, apex[0]) if apex[0] > 0 else resolve(wrong, apex, wrong[0])
    assert final == ()
    return steps + 1, max_derived


def unit_value(lit, inv, truth):
    t, x = inv[abs(lit)]
    val = truth[t].get(x, 0)
    return val if lit > 0 else 1 - val


def apex_dropped_sat(cells, var, groups, wrong, n):
    with Minisat22() as s:
        for c, cl in groups.items():
            if c == (n, 0):
                continue
            for clause in cl:
                s.add_clause(list(clause))
        s.add_clause(list(wrong))
        dropped_sat = s.solve()
    with Minisat22() as s:
        for cl in groups.values():
            for clause in cl:
                s.add_clause(list(clause))
        s.add_clause(list(wrong))
        full_unsat = not s.solve()
    return dropped_sat, full_unsat


def saturate(groups, wrong, bound):
    """Resolution closure keeping only resolvents of width <= bound."""
    clauses = {c for cl in groups.values() for c in cl} | {wrong}
    frontier = set(clauses)
    rounds = 0
    while frontier:
        rounds += 1
        new = set()
        cl_list = list(clauses)
        by_lit = {}
        for c in cl_list:
            for l in c:
                by_lit.setdefault(l, []).append(c)
        for a in frontier:
            for l in a:
                for b in by_lit.get(-l, ()):
                    r = set(a) - {l} | set(b) - {-l}
                    if len(r) > bound or any(-q in r for q in r):
                        continue
                    r = tuple(sorted(r, key=abs))
                    if r not in clauses:
                        new.add(r)
        if () in new:
            return True, rounds, len(clauses) + len(new)
        clauses |= new
        frontier = new
    return False, rounds, len(clauses)


def main():
    out = {'encoding': 'a4/a13 light-cone diamond, truth-table clauses over in-diamond essential parents',
           'rules': {}}
    for rule in RULES:
        rows = []
        for n in NS:
            cells, var, groups, wrong, truth, arity = build(rule, n)
            steps, max_derived = unit_refutation(cells, var, groups, wrong, truth)
            axiom_width = max(len(c) for cl in groups.values() for c in cl)
            apex_width = {len(c) for c in groups[(n, 0)]}
            dropped_sat, full_unsat = apex_dropped_sat(cells, var, groups, wrong, n)
            assert full_unsat and dropped_sat
            assert apex_width == {arity + 1} and max_derived == arity
            row = {'n': n, 'cells': len(cells), 'clauses': sum(len(c) for c in groups.values()) + 1,
                   'arity': arity, 'axiom_width': axiom_width, 'apex_clause_width': arity + 1,
                   'unit_refutation_steps': steps, 'unit_refutation_max_derived_width': max_derived,
                   'apex_dropped_satisfiable': dropped_sat, 'unsat': full_unsat,
                   'centre_value': truth[n][0]}
            if n <= SAT_MAX:
                refuted, rounds, size = saturate(groups, wrong, arity - 1)
                assert not refuted
                row['saturation_width_arity_minus_1'] = {'refutes': refuted, 'rounds': rounds,
                                                         'closure_size': size}
            rows.append(row)
        out['rules'][str(rule)] = {'essential_parents': essential(rule), 'rows': rows}
        print(rule, [(r['n'], r['unit_refutation_steps']) for r in rows][:4], 'width', rows[-1]['apex_clause_width'])
    out['min_refutation_width'] = {str(r): out['rules'][str(r)]['rows'][0]['arity'] + 1 for r in RULES}
    out['min_derived_width'] = {str(r): out['rules'][str(r)]['rows'][0]['arity'] for r in RULES}
    out['centre_columns_first_33'] = {str(r): [simulate(r, 32)[t][0] for t in range(33)] for r in RULES}
    out['script_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (HERE / 'b_width.json').write_text(json.dumps(out, indent=1, sort_keys=True)+'\n')


if __name__ == '__main__':
    main()
