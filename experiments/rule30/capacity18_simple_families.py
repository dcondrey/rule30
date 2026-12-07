"""Guarded all-parameter certificates for the 12 simple new cap18 patterns.

This covers only the ten one-star and two finite additions. Seven independent
two-star families are deliberately left to separate joint-orbit certificates.
Old cap17 orbit/census artifacts are not recomputed or modified.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

from aperiodic_mortality_audit import load_oracle, oracle_step, repeats
from capacity18_simple_family_independent import verify_separate_extrema

HERE = Path(__file__).resolve().parent


def main():
    started = time.monotonic()
    language = HERE/'capacity18-language-audit.json'
    saved = json.loads(language.read_text())
    for name, digest in saved['source_sha256'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == digest
    selected = [p for p in saved['new_capacity18_patterns']
                if sum(isinstance(x, dict) for x in p['parts']) <= 1]
    assert len(selected) == 12
    oracle = load_oracle()
    target = HERE/'capacity18-simple-families.json'
    # Resume previously completed new-family checks without repeating them.
    proofs = json.loads(target.read_text())['family_proofs'] if target.exists() else []
    completed = {p['cap32_pattern_index'] for p in proofs}
    assert len(completed) == len(proofs)
    for proof in proofs:
        assert proof['pattern'] in selected
        if 'independent' in proof:
            for name, digest in proof['independent']['source_sha256'].items():
                assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == digest

    def save():
        proved = [p for p in proofs if p.get('uniform_family_mortality_proved')]
        result = {'capacity': 18, 'selected_new_patterns': 12, 'all_new_patterns': 19,
                  'patterns_completed': len(proofs), 'patterns_proved': len(proved),
                  'all_12_simple_patterns_proved': len(proved) == 12,
                  'uniform_capacity18_mortality_proved_by_this_artifact': False,
                  'max_N_over_proved_patterns': max((p['N_max'] for p in proved), default=None),
                  'max_D_over_proved_patterns': max((p['D_max'] for p in proved), default=None),
                  'family_proofs': proofs,
                  'limits_per_periodic_family': {'depth': 31, 'period_cap': 2**21, 'seconds': 60},
                  'scope': 'Only the 10 new one-star and 2 new finite exact-Q2=18 patterns, all lengths and all repetition parameters in each closed family. Seven two-star additions and the old Q2<=17 families are outside this artifact.',
                  'seconds': time.monotonic()-started,
                  'source_sha256': {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                    for p in (Path(__file__), language,
                                              HERE/'six_ancestor_family_certificate.py',
                                              HERE/'six_ancestor_family_orbit.cpp',
                                              HERE/'verify_six_ancestor_family.py',
                                              HERE/'capacity18_simple_family_independent.py',
                                              HERE/'cumulative_history_transfer.py',
                                              HERE/'aperiodic_mortality_audit.py', HERE/'panel/cert33.py')}}
        target.write_text(json.dumps(result, indent=2)+'\n')

    for pattern in selected:
        i = pattern['cap32_pattern_index']
        if i in completed:
            continue
        stars = [j for j, x in enumerate(pattern['parts']) if isinstance(x, dict)]
        proof = {'cap32_pattern_index': i, 'pattern': pattern}
        if not stars:
            endpoint = ''.join(pattern['parts'])+pattern['birth_suffix']
            word = tuple(map(int, endpoint))
            tape = pattern['scalars']
            for _ in range(64):
                answer = oracle_step(word, oracle)
                if answer is None:
                    break
                word, s = answer
                tape += str(s)
            else:
                raise RuntimeError('Singleton temporal guard cap')
            proof.update(kind='finite', uniform_family_mortality_proved=True,
                         endpoint=endpoint, N_max=len(tape), D_max=repeats(tape),
                         attaining_tape=tape, frozen_oracle=True)
        else:
            j = stars[0]
            prefix = ''.join(pattern['parts'][:j])
            body = pattern['parts'][j]['repeat']
            suffix = ''.join(pattern['parts'][j+1:])+pattern['birth_suffix']
            primary_path = HERE/f'capacity18-simple-family-{i:02d}.json'
            if not primary_path.exists():
                subprocess.run([sys.executable, str(HERE/'six_ancestor_family_certificate.py'),
                                '--prefix', prefix, '--body', body, '--suffix', suffix,
                                '--initial-tape', pattern['scalars'], '--depth', '31',
                                '--period-cap', str(2**21), '--seconds', '60',
                                '--output', str(primary_path)], check=True, stdout=subprocess.DEVNULL)
            primary = json.loads(primary_path.read_text())
            proof.update(kind='one_star', primary_certificate=primary_path.name,
                         uniform_family_mortality_proved=primary['uniform_family_mortality_proved'])
            if primary['uniform_family_mortality_proved']:
                independent = verify_separate_extrema(primary_path)
                proof.update(N_max=independent['max_original_successful_updates'],
                             D_max=independent['max_original_repeats'],
                             N_attainment=independent['N_attainment'],
                             D_attainment=independent['D_attainment'], independent=independent)
            else:
                proof['last_row'] = primary['rows'][-1] if primary['rows'] else None
        proofs.append(proof)
        save()
        print(json.dumps({k: v for k, v in proof.items()
                          if k not in ('independent', 'pattern', 'last_row')}), flush=True)
    print(json.dumps({'complete': True, 'patterns_proved': sum(p['uniform_family_mortality_proved'] for p in proofs),
                      'artifact': str(target), 'seconds': time.monotonic()-started}), flush=True)
    save()


if __name__ == '__main__':
    main()
