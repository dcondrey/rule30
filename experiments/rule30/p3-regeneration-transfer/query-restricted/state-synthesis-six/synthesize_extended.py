"""Six-label SAT synthesis with the user's complete decoder input scope."""
from __future__ import annotations

import importlib.util
import itertools
import json
from pathlib import Path

from pysat.solvers import Solver

from synthesize import BASE, HERE, ROOT, build, digest, load_cases, solve


def snapshots(cases: list[dict]) -> tuple[list[dict], dict]:
    helper_path = BASE / 'nonlocal-directory-stack/verify.py'
    spec = importlib.util.spec_from_file_location('certified_pending_stack', helper_path)
    assert spec is not None and spec.loader is not None
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    saved = json.loads((BASE / 'nonlocal-directory-stack/blocking_witnesses.json').read_text())
    old = {(r['root_clock'], r['start'], r['width'], r['site']): r for r in saved['blocking_witnesses']}
    extended = []
    evidence = []
    for c in cases:
        n, a, m, j = (c[k] for k in ('n', 'a', 'm', 'j'))
        assert j == 0
        stack, directory, metrics = helper.cold_stack(n, a, m)
        directory_entries = [{'key': key, 'value': value} for key, value in sorted(directory.items())]
        canonical_stack = json.loads(json.dumps(stack))
        canonical_directory = json.loads(json.dumps(directory_entries))
        if (n, a, m, j) in old:
            witness = old[n, a, m, j]
            assert canonical_stack == witness['cold_stack']
            assert canonical_directory == witness['completed_directory']
        nu = (n % 32) // 16
        chi = ((a // (2 * m)) ^ (n // (4 * m))) & 1
        kappa = ((a // (2 * m)) ^ (a // (4 * m)) ^ (n // (4 * m))) & 1
        observation = json.dumps({'directory': canonical_directory, 'stack': canonical_stack},
                                 sort_keys=True, separators=(',', ':'))
        meta = [n, m, j, a % (2 * m), nu, chi, kappa, observation]
        extended.append({**c, 'meta': meta})
        evidence.append({'case': [n, a, m, j], 'nu_chi_kappa': [nu, chi, kappa],
                         'directory': canonical_directory, 'stack': canonical_stack,
                         'product_leaves_initialized': metrics['product_leaves_initialized']})
    assert len({tuple(c['meta']) for c in extended}) == len(extended)
    return extended, {'helper_sha256': digest(helper_path), 'observations': evidence,
                      'old_transport_functions_executed': 0}


def four_used_control(cases: list[dict]) -> dict:
    cnf, pool, metas = build(6, cases)
    used = [pool.id(('used', s)) for s in range(6)]
    for index in range(len(cases)):
        for state in range(6):
            cnf.append([-pool.id(('assign', index, state)), used[state]])
    for selected in itertools.combinations(used, 5):
        cnf.append([-var for var in selected])
    cnf.to_file(str(HERE / 'extended_six_four_used.cnf'))
    with Solver(name='g4', bootstrap_with=cnf.clauses) as solver:
        assert solver.solve(), 'Expanded six-label capacity control unexpectedly UNSAT'
        model = solver.get_model()
    assert model is not None
    assert all(any(literal in model for literal in clause) for clause in cnf.clauses)
    positive = {literal for literal in model if literal > 0}
    assignment = []
    for index in range(len(cases)):
        labels = [s for s in range(6) if pool.id(('assign', index, s)) in positive]
        assert len(labels) == 1
        assignment.append(labels[0])
    actual_used = sorted(set(assignment))
    assert len(actual_used) == 4
    labels = [{'state': s, 'E': int(pool.id(('E', s)) in positive),
               'Q': int(pool.id(('Q', s)) in positive)} for s in range(6)]
    decoder = [{'meta': meta, 'R_by_state': [int(pool.id(('R', meta, s)) in positive)
                                            for s in range(6)]} for meta in metas]
    for c, state in zip(cases, assignment):
        assert (labels[state]['E'], labels[state]['Q']) == (c['E'], c['Q'])
        assert next(r for r in decoder if tuple(r['meta']) == tuple(c['meta']))['R_by_state'][state] == c['R']
    (HERE / 'extended_six_four_used.model').write_text(' '.join(map(str, model)) + ' 0\n')
    report = {'status': 'SAT', 'available_labels': 6, 'used_labels': actual_used,
              'used_label_count': 4, 'case_states': assignment,
              'labels': labels, 'decoder': decoder,
              'clause_check': 'PASS', 'semantic_check': 'PASS',
              'scope': 'All certified finite cases fit four selected labels when the complete inputs are permitted; no initializer or fast algorithm follows'}
    (HERE / 'extended_six_four_used.json').write_text(json.dumps(report, indent=2) + '\n')
    return report


def main() -> None:
    cases, hashes = load_cases()
    extended, snapshot_evidence = snapshots(cases)
    six = solve(6, extended, 'extended_six_state')
    assert six['status'] == 'SAT'
    control = four_used_control(extended)
    a = next(c for c in extended if c['a'] == 512 and c['m'] == 16)
    b = next(c for c in extended if c['a'] == 672 and c['m'] == 16)
    assert (a['E'], a['Q'], b['E'], b['Q']) == (1, 0, 1, 0)
    assert (a['R'], b['R']) == (1, 0)
    assert a['meta'] != b['meta']
    report = {'status': 'PASS', 'primary_result': 'SAT', 'decoder_scope': 'State, n,m,j,phase, scaled-start bits, full directory/stack',
              'six_state': six, 'four_used_capacity_control': control,
              'case_count': len(cases), 'all_observation_inputs_distinct': True,
              'same_E_Q_different_XOR_pair': {'starts': [512, 672], 'width': 16,
                                           'outer_XORs': [1, 0], 'full_inputs_distinct': True},
              'snapshot_evidence': snapshot_evidence, 'source_sha256': hashes,
              'spec_sha256': digest(HERE / 'EXTENDED_SYNTHESIS.md'),
              'synthesizer_sha256': digest(Path(__file__)),
              'state_lower_bound_in_expanded_finite_model': 4,
              'limits': 'No six-state necessity or universal n/2 descriptor theorem in the expanded model; no all-n fast initializer'}
    (HERE / 'extended_verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'six_state': 'SAT', 'used_labels_in_capacity_control': 4,
                      'certified_physical_cases': len(cases), 'old_transports_run': 0}, indent=2))


if __name__ == '__main__':
    main()
