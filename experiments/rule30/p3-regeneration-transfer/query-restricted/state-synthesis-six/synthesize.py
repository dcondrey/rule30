"""SAT synthesis of all finite E,Q-preserving label/decoder assignments."""
from __future__ import annotations

import hashlib
import importlib.metadata
import itertools
import json
from pathlib import Path

from pysat.formula import CNF, IDPool
from pysat.solvers import Solver

ROOT = Path('/Volumes/A/researchpapers/13-rule30')
HERE = Path(__file__).resolve().parent
BASE = HERE.parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_cases() -> tuple[list[dict], dict[str, str]]:
    inputs = {
        'four_gate': BASE / 'four-state-deferred-product/gates.json',
        'four': BASE / 'four-state-deferred-product/blocking_witnesses.json',
        'first': BASE / 'scale-dependent-five-state/first_child_verification.json',
        'lift': BASE / 'scale-dependent-five-state/scale_lift_verification.json',
        'five': BASE / 'scale-dependent-five-state/blocking_witnesses.json',
        'nonlocal': BASE / 'nonlocal-directory-stack/blocking_witnesses.json',
        'nonlocal_gate': BASE / 'nonlocal-directory-stack/gates.json',
    }
    data = {k: json.loads(p.read_text()) for k, p in inputs.items()}
    assert data['four_gate']['attempt_status'] == data['four']['status'] == 'KILL'
    assert data['five']['attempt_status'] == data['nonlocal']['attempt_status'] == 'KILL'
    assert data['nonlocal_gate']['status'] == 'PASS'
    assert data['four_gate']['artifact_sha256'][str(inputs['four'])] == digest(inputs['four'])
    gathered: list[tuple[str, dict]] = []
    gathered.extend(('four', r) for r in data['four']['actual_context_profiles'])
    gathered.append(('first', data['first']['first_child']))
    gathered.append(('lift', data['lift']['scale_lifted_child']))
    gathered.extend(('five', r) for r in data['five']['tested_until_first_failure'])
    gathered.extend(('five', r) for r in data['five']['blocking_witnesses'])
    gathered.extend(('nonlocal', {**r, **r['actual_singleton_context']})
                    for r in data['nonlocal']['blocking_witnesses'])
    merged: dict[tuple, dict] = {}
    for source, row in gathered:
        n, a, m, j = (row[k] for k in ('root_clock', 'start', 'width', 'site'))
        e, u, v, q = (row[k] for k in ('E', 'U', 'V', 'Q'))
        r = row['outer_xor'] if 'outer_xor' in row else row['required_outer_xor']
        assert all(type(x) is int and x in (0, 1) for x in (e, u, v, q, r))
        assert q == u * v and r == u ^ v
        case = {'n': n, 'a': a, 'm': m, 'j': j, 'E': e, 'U': u, 'V': v,
                'Q': q, 'R': r, 'meta': [n, m, j, a % (2 * m)]}
        key = (n, a, m, j)
        if key in merged:
            assert {k: v for k, v in merged[key].items() if k != 'sources'} == case
            merged[key]['sources'].append(source)
        else:
            merged[key] = {**case, 'sources': [source]}
    cases = [merged[k] for k in sorted(merged)]
    return cases, {str(p.relative_to(ROOT)): digest(p) for p in inputs.values()}


def step(row: set[int], rule: int) -> set[int]:
    if not row:
        return set()
    return {j for j in range(min(row) - 1, max(row) + 2)
            if (rule >> (4 * int(j - 1 in row) + 2 * int(j in row)
                         + int(j + 1 in row))) & 1}


def source_checks(cases: list[dict]) -> dict:
    horizon = max(c['a'] + 2 * c['m'] for c in cases)
    rows = [{0}]
    for _ in range(horizon):
        rows.append(step(rows[-1], 30))
    evidence = []
    for c in cases:
        a, m, j = c['a'], c['m'], c['j']
        linear = rows[a]
        for _ in range(m):
            linear = step(linear, 150)
        assert linear == ({i - m for i in rows[a]} ^ rows[a] ^ {i + m for i in rows[a]})
        e, u, v = [int(i in rows[a + m]) ^ int(i in linear) for i in (j, j - m, j + m)]
        assert (e, u, v, u * v, u ^ v) == (c['E'], c['U'], c['V'], c['Q'], c['R'])
        evidence.append({'case': [c[k] for k in ('n', 'a', 'm', 'j')],
                         'selected_clock': a + 2 * m, 'physical_center': int(j in rows[a + 2 * m]),
                         'actual_profile': [e, u * v, u ^ v]})
    return {'status': 'PASS', 'horizon': horizon, 'cases': evidence,
            'method': 'Original Rule 30 singleton truth table; separate Rule 150 truth-table shadow'}


def build(k: int, cases: list[dict]) -> tuple[CNF, IDPool, list[tuple]]:
    pool = IDPool()
    clauses: list[list[int]] = []
    metas = sorted({tuple(c['meta']) for c in cases})
    for index, c in enumerate(cases):
        assignment = [pool.id(('assign', index, state)) for state in range(k)]
        clauses.append(assignment)
        clauses.extend([-a, -b] for a, b in itertools.combinations(assignment, 2))
        for state, literal in enumerate(assignment):
            for field in ('E', 'Q'):
                value = pool.id((field, state))
                clauses.append([-literal, value if c[field] else -value])
            value = pool.id(('R', tuple(c['meta']), state))
            clauses.append([-literal, value if c['R'] else -value])
    return CNF(from_clauses=clauses), pool, metas


def contradicts(clauses: list[tuple[int, ...]], assumptions: list[int]) -> bool:
    values: dict[int, bool] = {}
    for literal in assumptions:
        var, value = abs(literal), literal > 0
        if var in values and values[var] != value:
            return True
        values[var] = value
    while True:
        changed = False
        for clause in clauses:
            unresolved = []
            satisfied = False
            for literal in clause:
                var = abs(literal)
                if var not in values:
                    unresolved.append(literal)
                elif values[var] == (literal > 0):
                    satisfied = True
                    break
            if satisfied:
                continue
            if not unresolved:
                return True
            if len(unresolved) == 1:
                literal = unresolved[0]
                values[abs(literal)] = literal > 0
                changed = True
        if not changed:
            return False


def check_drup(cnf: CNF, proof: list[str]) -> dict:
    clauses = [tuple(c) for c in cnf.clauses]
    additions = deletions = 0
    final_empty = False
    for line in proof:
        tokens = line.split()
        assert tokens and tokens[-1] == '0'
        if tokens[0] == 'd':
            deletions += 1
            continue
        clause = tuple(int(x) for x in tokens[:-1])
        assert all(x != 0 for x in clause)
        assert contradicts(clauses, [-x for x in clause]), 'Non-RUP proof addition'
        clauses.append(clause)
        additions += 1
        final_empty = not clause
    assert final_empty, 'UNSAT proof does not end with an independently checked empty clause'
    return {'status': 'PASS', 'RUP_additions': additions, 'deletions_retained': deletions,
            'soundness': 'All original and proved implied clauses are retained; deletions need not remove them'}


def solve(k: int, cases: list[dict], prefix: str) -> dict:
    cnf, pool, metas = build(k, cases)
    cnf.to_file(str(HERE / f'{prefix}.cnf'))
    (HERE / f'{prefix}_variables.json').write_text(json.dumps(
        [{'id': var, 'meaning': pool.obj(var)} for var in range(1, pool.top + 1)], indent=2) + '\n')
    with Solver(name='g4', bootstrap_with=cnf.clauses, with_proof=True) as solver:
        sat = solver.solve()
        model = solver.get_model() if sat else None
        proof = solver.get_proof() if not sat else None
    report = {'states': k, 'status': 'SAT' if sat else 'UNSAT',
              'variables': cnf.nv, 'clauses': len(cnf.clauses), 'solver': 'Glucose4',
              'python_sat_version': importlib.metadata.version('python-sat')}
    if sat:
        assert model is not None
        positive = {v for v in model if v > 0}
        assert all(any(literal in model for literal in clause) for clause in cnf.clauses)
        assignment = []
        for index, c in enumerate(cases):
            states = [s for s in range(k) if pool.id(('assign', index, s)) in positive]
            assert len(states) == 1
            assignment.append(states[0])
        labels = [{'state': s, 'E': int(pool.id(('E', s)) in positive),
                   'Q': int(pool.id(('Q', s)) in positive)} for s in range(k)]
        decoder = [{'meta': meta, 'R_by_state': [int(pool.id(('R', meta, s)) in positive)
                                                for s in range(k)]} for meta in metas]
        for c, s in zip(cases, assignment):
            assert (labels[s]['E'], labels[s]['Q']) == (c['E'], c['Q'])
            assert next(r for r in decoder if tuple(r['meta']) == tuple(c['meta']))['R_by_state'][s] == c['R']
        report.update({'case_states': assignment, 'labels': labels, 'decoder': decoder,
                       'clause_check': 'PASS', 'semantic_check': 'PASS'})
        (HERE / f'{prefix}.model').write_text(' '.join(map(str, model)) + ' 0\n')
    else:
        assert proof is not None
        (HERE / f'{prefix}.drup').write_text('\n'.join(proof) + '\n')
        report['proof_check'] = check_drup(cnf, proof)
    (HERE / f'{prefix}.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({key: report[key] for key in ('states', 'status', 'variables', 'clauses')}, indent=2), flush=True)
    return report


def clique(cases: list[dict]) -> list[int]:
    for selected in itertools.combinations(range(len(cases)), 6):
        if all((cases[a]['E'], cases[a]['Q']) != (cases[b]['E'], cases[b]['Q']) or
               (cases[a]['meta'] == cases[b]['meta'] and cases[a]['R'] != cases[b]['R'])
               for a, b in itertools.combinations(selected, 2)):
            return list(selected)
    raise AssertionError('No six-case incompatibility certificate found')


def main() -> None:
    cases, hashes = load_cases()
    evidence = source_checks(cases)
    (HERE / 'cases.json').write_text(json.dumps({'cases': cases, 'source_sha256': hashes,
                                              'independent_checks': evidence}, indent=2) + '\n')
    six = solve(6, cases, 'six_state')
    assert six['status'] == 'SAT', 'Six-state UNSAT needs a separately scoped theorem review'
    five = solve(5, cases, 'five_state_capacity')
    assert five['status'] == 'UNSAT'
    witness_indices = clique(cases)
    semantic = [{'E': e, 'U': u, 'V': v, 'Q': u * v, 'R': u ^ v,
                 'meta': [0], 'input': [e, u, v]}
                for e, u, v in itertools.product(range(2), repeat=3)]
    summary = solve(6, semantic, 'uniform_summary')
    assert summary['status'] == 'SAT'
    table = {'status': 'SAT', 'states': 6,
             'labels': [{**label, 'R': summary['decoder'][0]['R_by_state'][label['state']]}
                        for label in summary['labels']],
             'encoding': [{'EUV': c['input'], 'state': s}
                          for c, s in zip(semantic, summary['case_states'])],
             'origin': 'All labels and encodings synthesized by SAT; input defects must still be obtained'}
    assert len({(l['E'], l['Q'], l['R']) for l in table['labels']}) == 6
    (HERE / 'summary_table.json').write_text(json.dumps(table, indent=2) + '\n')
    report = {'status': 'PASS', 'primary_result': 'SAT', 'six_state': six,
              'five_state_capacity': five, 'incompatibility_clique': witness_indices,
              'witnesses': [cases[i] for i in witness_indices],
              'state_lower_bound': 6, 'summary_table': 'summary_table.json',
              'model': 'E,Q from state; R from state and n,m,j,a mod(2m); finite certified contexts',
              'limits': 'No synthesized source initializer, sublinear descriptor bound, or general P3 lower bound',
              'source_sha256': hashes, 'spec_sha256': digest(HERE / 'SYNTHESIS.md'),
              'synthesizer_sha256': digest(Path(__file__))}
    (HERE / 'synthesis_verification.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
