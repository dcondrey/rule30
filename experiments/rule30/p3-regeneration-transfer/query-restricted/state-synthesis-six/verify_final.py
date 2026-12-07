"""Run the seven required gates and preserve prior certificates."""
from __future__ import annotations

import hashlib
import json
import shlex
import subprocess
from pathlib import Path

from synthesize import BASE, HERE, ROOT, digest


def protection() -> dict:
    baseline = json.loads((BASE / 'scale-dependent-five-state/protected_input.json').read_text())
    current = {name: digest(ROOT / name) for name in baseline['protected_sha256']}
    assert current == baseline['protected_sha256'] and len(current) == 41
    d1 = digest(ROOT / 'docs/rule30/RESULTS-p3/RESULTS-p3-actual-orbit-decoder-causality.md')
    assert d1 == baseline['canonical_D1_sha256']
    guard = hashlib.sha256(json.dumps(current, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    assert guard == 'b613b1940b8f7e4b8a979a4f9993d173a1f3ef7481542d573b6be74abd6eae18'
    return {'protected_file_count': 41, 'protected_sha256': current,
            'canonical_D1_sha256': d1, 'guard_digest_sha256': guard}


def main() -> None:
    before = protection()
    certificates = {}
    for folder in ('four-state-deferred-product', 'scale-dependent-five-state', 'nonlocal-directory-stack'):
        for p in (BASE / folder).iterdir():
            if p.is_file():
                certificates[str(p.relative_to(ROOT))] = digest(p)
    prior = json.loads((BASE / 'consumer_final_verification.json').read_text())
    assert len(prior['checks']) == 7
    checks = []
    for index, old in enumerate(prior['checks'], 1):
        command = shlex.split(old['command'])
        assert command[:5] == ['uv', 'run', '--offline', '--no-project', 'python']
        log = HERE / f'gate{index}.log'
        with log.open('w') as stream:
            result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
        assert result.returncode == 0, f'Gate {index} failed: {log}'
        receipt = ROOT / old['receipt']
        assert digest(receipt) == old['receipt_sha256']
        if index != 1:
            assert json.loads(receipt.read_text())['status'] == 'PASS'
        checks.append({'command': old['command'], 'verified_execution_exit_code': 0,
                       'status': 'PASS', 'receipt': old['receipt'],
                       'receipt_sha256': digest(receipt), 'log': str(log.relative_to(ROOT))})
        print(f'gate {index}/7 PASS', flush=True)
    diff = subprocess.run(['git', 'diff', '--check'], cwd=ROOT, capture_output=True, text=True)
    (HERE / 'git_diff_check.log').write_text(diff.stdout + diff.stderr)
    assert diff.returncode == 0
    assert protection() == before
    assert all(digest(ROOT / name) == expected for name, expected in certificates.items())
    assert Path('/tmp/p3_lower_bound.md').read_bytes() == (HERE / 'LOWER_BOUND.md').read_bytes()
    for name in ('synthesis_verification.json', 'extended_verification.json', 'consumer_verification.json'):
        assert json.loads((HERE / name).read_text())['status'] == 'PASS'
    phase = json.loads((HERE / 'synthesis_verification.json').read_text())
    assert phase['synthesizer_sha256'] == digest(HERE / 'synthesize.py')
    extended = json.loads((HERE / 'extended_verification.json').read_text())
    assert extended['synthesizer_sha256'] == digest(HERE / 'synthesize_extended.py')
    consumer = json.loads((HERE / 'consumer_verification.json').read_text())
    assert all(digest(HERE / name) == expected for name, expected in consumer['sha256'].items())
    artifacts = {str(p.relative_to(ROOT)): digest(p) for p in HERE.iterdir()
                 if p.is_file() and p.name != 'final_verification.json'}
    report = {'status': 'PASS', 'six_state_full_scope': 'SAT', 'minimum_used_labels_in_finite_full_scope': 4,
              'phase_only_minimum_labels': 6, 'eager_six_state_minimum_dyadic_leaves': 'n/2',
              'checks': checks, 'git_diff_check': 'PASS', **before,
              'previous_class_artifacts_sha256': certificates,
              'artifacts_sha256': artifacts,
              'scope': 'Scoped SAT and constructor bounds; no general P3 or full-input o(n) exclusion'}
    (HERE / 'final_verification.json').write_text(json.dumps(report, indent=2) + '\n')
    print('Final gate PASS; all 41 protected files and three killed-class directories preserved.', flush=True)


if __name__ == '__main__':
    main()
