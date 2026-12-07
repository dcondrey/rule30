"""Kernel-check finite signature entry with an unchanged local dependency.

All compiled dependencies and the deliberately corrupted control stay in a
temporary directory. The repository receives only the verification receipt.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = HERE / 'FiniteSignatureEntry.lean'
DEPENDENCY = HERE.parent / 'signature-wall-audit' / 'SignatureWall.lean'
RECEIPT = HERE / 'finite_signature_entry_lean_verification.json'


def invoke(command, env=None):
    return subprocess.run(command, cwd=ROOT, env=env, text=True,
                          capture_output=True, timeout=30)


def output(result):
    return result.stdout + result.stderr


def checked_axioms(text):
    assert 'sorryAx' not in text
    assert 'warning:' not in text
    allowed = {'propext', 'Quot.sound'}
    found = set()
    for match in re.finditer(r'depends on axioms: \[([^]]*)\]', text):
        names = {name.strip() for name in match.group(1).split(',') if name.strip()}
        assert names <= allowed, names
        found |= names
    assert found, 'Missing axiom audit output'
    return sorted(found)


def main():
    version = invoke(['lean', '--version'])
    assert version.returncode == 0, output(version)
    source_text = SOURCE.read_text()
    assert not re.search(r'\b(sorry|admit|axiom)\b', source_text)
    with tempfile.TemporaryDirectory(prefix='rule30-finite-signature-entry-') as temp:
        work = Path(temp)
        dependency = invoke(['lean', '-o', str(work / 'SignatureWall.olean'),
                             str(DEPENDENCY)])
        assert dependency.returncode == 0, output(dependency)
        dependency_axioms = checked_axioms(output(dependency))
        env = os.environ.copy()
        env['LEAN_PATH'] = str(work) + (
            os.pathsep + env['LEAN_PATH'] if env.get('LEAN_PATH') else '')
        proof = invoke(['lean', str(SOURCE)], env)
        assert proof.returncode == 0, output(proof)
        axioms = checked_axioms(output(proof))

        # Change the actual constructive recurrence, retaining its asserted
        # factorization. The unchanged proof must reject the wrong chronology.
        correct = ('  | t+1 => residual (core s c t) (s t) ++\n'
                   '      [choose (root (core s c t) (s t)) (c t)]')
        wrong = ('  | t+1 => [choose (root (core s c t) (s t)) (c t)] ++\n'
                 '      residual (core s c t) (s t)')
        assert source_text.count(correct) == 1
        corrupt = work / 'WrongEntryChronology.lean'
        corrupt.write_text(source_text.replace(correct, wrong))
        rejected = invoke(['lean', str(corrupt)], env)
        assert rejected.returncode != 0 and 'error:' in output(rejected)
        assert 'change' in output(rejected) or 'unsolved goals' in output(rejected)
        rejection_output = output(rejected).replace(str(work), '<temporary>')

    record = {
        'status': 'PASS', 'admissions': False,
        'toolchain': output(version).strip(),
        'replay_command': ('uv run --no-project python '
                           'experiments/rule30/tp3-image-rank/'
                           'verify_finite_signature_entry.py'),
        'source': str(SOURCE.relative_to(ROOT)),
        'source_sha256': sha256(SOURCE.read_bytes()).hexdigest(),
        'dependency': str(DEPENDENCY.relative_to(ROOT)),
        'dependency_sha256': sha256(DEPENDENCY.read_bytes()).hexdigest(),
        'checker_sha256': sha256(Path(__file__).read_bytes()).hexdigest(),
        'axioms': axioms, 'dependency_axioms': dependency_axioms,
        'compiler_output': output(proof),
        'proved': [
            'Exact whole-stream forward-word factorization for every initial stream, boundary history, and time',
            'Word cascade on zero equals the signature given by successive interior-scan parities',
            'Entry for every stream vanishing at and above N, for every time t>=N, with a constructed word of length t',
            'Entry for Nat.testBit x at every t>=bitLength(x), where bitLength(0)=0 and bitLength(x)=log2(x)+1 otherwise',
            'Explicit counterexamples to reversing the constructed word and to the constructed length-t signature identity before the bit-length threshold; no sharpness of arbitrary signature-image entry is claimed',
        ],
        'not_formalized': [
            'The separate packed natural-number bitwise formula for H_c; the orbit uses the exact Rule30 wall on bit streams',
            'Periodic mortality, arithmetic-progression zeros, or any prize conclusion',
            'The separate 011 reversal conjugacy and full coding-origin lifetime reduction',
        ],
        'wrong_chronology_control': {
            'status': 'REJECTED', 'exit_code': rejected.returncode,
            'compiler_output': rejection_output,
        },
    }
    RECEIPT.write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({key: record[key] for key in
                      ('status', 'source_sha256', 'axioms', 'admissions')}))


if __name__ == '__main__':
    main()
