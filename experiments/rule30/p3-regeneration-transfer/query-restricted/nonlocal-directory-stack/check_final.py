"""Required final gates and preservation receipt for the nonlocal attempt."""
from __future__ import annotations

import hashlib
import json
import shlex
import subprocess
from pathlib import Path

from verify import BASE, HERE, ROOT, digest, protected_check, transport


GUARD = 'b613b1940b8f7e4b8a979a4f9993d173a1f3ef7481542d573b6be74abd6eae18'


def main() -> None:
    protection = protected_check()
    prior = json.loads((BASE / 'consumer_final_verification.json').read_text())
    assert prior['status'] == 'PASS' and len(prior['checks']) == 7
    frozen = [BASE / d / name for d in ('four-state-deferred-product', 'scale-dependent-five-state')
              for name in ('blocking_witnesses.json', 'first_transport_spec.md', 'attempt.md', 'verify.py')]
    frozen_hashes = {str(p.relative_to(ROOT)): digest(p) for p in frozen}
    assert digest(Path('/tmp/p3_verify.py')) == digest(HERE / 'verify.py')
    reports = [json.loads((HERE / name).read_text()) for name in
               ('first_child_verification.json', 'requested_control_verification.json')]
    assert [(r['start'], r['width'], r['selected_clock']) for r in reports] == [(704, 32, 768), (512, 16, 544)]
    solver_controls = []
    for report in reports:
        assert report['status'] == 'PASS' and report['attempt_status'] == 'KILL'
        assert report['spec_sha256'] == digest(HERE / 'first_transport_spec.md')
        assert report['verifier_sha256'] == digest(HERE / 'verify.py')
        assert report['immediate_backtrack']
        assert report['metrics']['product_leaves_initialized'] == 0
        assert report['metrics']['recursive_consumer_calls'] == 0
        assert report['transport']['status'] == 'UNRESOLVED'
        assert report['ambiguity_certificate']['actual_outer_xor'] == 1
        assert report['ambiguity_certificate']['algebraic_completion_outer_xor'] == 0
        a, m = report['start'], report['width']
        directory = {tuple(entry['key']): entry['value'] for entry in report['completed_directory']}
        context = report['actual_singleton_context']
        directory.update({('D', a, 2 * m, 0): context['parent_defect'],
                          ('D', a, m, 0): context['E'],
                          ('D', a + m, m, 0): context['late_correction']})
        resolved = transport(report['cold_stack'], directory, a, m)
        assert resolved['status'] == 'DETERMINED' and resolved['outer_xor'] == 1
        solver_controls.append({'start': a, 'width': m, 'status': 'PASS',
                                'scope': 'Reference-valued completed-parent solver control only; not cold initialization'})
    progress_path = HERE / 'gate_progress.json'
    progress = json.loads(progress_path.read_text()) if progress_path.exists() else {}
    checks = []
    for index, check in enumerate(prior['checks'], 1):
        command = shlex.split(check['command'])
        assert command[:5] == ['uv', 'run', '--offline', '--no-project', 'python']
        log = HERE / f'gate{index}.log'
        saved = progress.get(str(index))
        if saved is None:
            with log.open('w') as stream:
                result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
            saved = {'command': check['command'], 'exit_code': result.returncode,
                     'checker_sha256': digest(ROOT / command[5]), 'log_sha256': digest(log)}
            progress[str(index)] = saved
            progress_path.write_text(json.dumps(progress, indent=2) + '\n')
        assert saved['command'] == check['command']
        assert saved['checker_sha256'] == digest(ROOT / command[5])
        assert saved['log_sha256'] == digest(log)
        assert saved['exit_code'] == 0, f'Gate {index} failed; see {log}'
        receipt = ROOT / check['receipt']
        payload = json.loads(receipt.read_text())
        if index == 1:
            assert 'status' not in payload and 'source_sha256' in payload
        else:
            assert payload['status'] == 'PASS'
        assert digest(receipt) == check['receipt_sha256'], f'Changed legacy receipt: {receipt}'
        checks.append({'command': check['command'], 'verified_execution_exit_code': saved['exit_code'],
                       'status': 'PASS', 'receipt': check['receipt'], 'receipt_sha256': digest(receipt),
                       'log': str(log.relative_to(ROOT)), 'log_sha256': digest(log)})
        print(f'gate {index}/7 PASS', flush=True)
    diff = subprocess.run(['git', 'diff', '--check'], cwd=ROOT, capture_output=True, text=True)
    (HERE / 'git_diff_check.log').write_text(diff.stdout + diff.stderr)
    assert diff.returncode == 0, 'git diff --check failed; see git_diff_check.log'
    after = protected_check()
    assert after == protection
    assert {str(p.relative_to(ROOT)): digest(p) for p in frozen} == frozen_hashes
    guard = hashlib.sha256(json.dumps(after['protected_sha256'], sort_keys=True,
                                      separators=(',', ':')).encode()).hexdigest()
    assert guard == GUARD
    combined = {'status': 'PASS', 'attempt_status': 'KILL', 'perspective': 3,
                'scope': 'Preregistered nonlocal linear closure on a pending-first cold stack, not all nonlocal consumers',
                'first_uncertain_test': '704->768 isolated; immediate backtrack',
                'requested_control': '512->544 isolated after backtrack; no recursive continuation',
                'spec_sha256': digest(HERE / 'first_transport_spec.md'),
                'blocking_witnesses': [{k: r[k] for k in
                    ('root_clock', 'start', 'width', 'site', 'selected_clock', 'transport', 'cold_stack',
                     'completed_directory', 'metrics', 'actual_singleton_context', 'ambiguity_certificate')}
                    for r in reports],
                'solver_controls': solver_controls,
                'source_method': 'Independent original Rule 30 singleton and Rule 150 truth-table evolution',
                'transport_limits': 'UNRESOLVED is not zero; the null-vector alternate is not a second singleton orbit'}
    (HERE / 'blocking_witnesses.json').write_text(json.dumps(combined, indent=2) + '\n')
    attempt = (HERE / 'attempt.md').read_text().split('\nFinal required checks:')[0]
    attempt += '''\nFinal required checks:\n\nThe separately requested 512->544 isolated test also returns UNRESOLVED:\n(E,U,V,Q)=(1,0,1,0), required XOR=1, actual center=0. It uses seven\nstack frames and five completed source facts, with no initialized product\nleaf. This diagnostic occurred after the 704 backtrack and did not\ncontinue or repair the consumer. Its certificate is\nrequested_control_verification.json; both are in blocking_witnesses.json.\n\nTwo completed-parent positive controls verify that the algebraic solver\nreturns the required XOR=1 when P,E,T really are available. Their\nreference values are never inserted into either cold-test directory.\n\nAll seven commands from consumer_final_verification.json and\ngit diff --check PASS. All 41 protected files and both previous kills\nare byte-preserved. D1 SHA256 remains\n3c37c9b1dfb23e13bd2a467cf1f249c8d0802dec00d25a24da48e3f82a180cb5;\ncompact sorted protected-map Guard remains\nb613b1940b8f7e4b8a979a4f9993d173a1f3ef7481542d573b6be74abd6eae18.\nNo commit, push, or submission. No next perspective is claimed.\n'''
    assert reports[1]['metrics']['stack_frames_created'] == 7
    (HERE / 'attempt.md').write_text(attempt)
    Path('/tmp/p3_attempt.md').write_text(attempt)
    artifacts = [HERE / name for name in ('first_transport_spec.md', 'verify.py', 'check_final.py',
                 'attempt.md', 'first_child_verification.json', 'requested_control_verification.json',
                 'blocking_witnesses.json', 'git_diff_check.log')]
    final = {'status': 'PASS', 'attempt_status': 'KILL', 'perspective': 3,
             'checks': checks, 'git_diff_check': 'PASS', **after,
             'guard_digest_sha256': guard, 'previous_kill_artifacts_sha256': frozen_hashes,
             'artifacts_sha256': {str(p.relative_to(ROOT)): digest(p) for p in artifacts},
             'scope': combined['scope']}
    (HERE / 'gates.json').write_text(json.dumps(final, indent=2) + '\n')
    print(json.dumps({'status': 'PASS', 'attempt_status': 'KILL', 'seven_checkers': 'PASS',
                      'git_diff_check': 'PASS', 'protected_files': 41,
                      'D1_sha256': after['canonical_D1_sha256'], 'Guard_sha256': guard}, indent=2), flush=True)


if __name__ == '__main__':
    main()
