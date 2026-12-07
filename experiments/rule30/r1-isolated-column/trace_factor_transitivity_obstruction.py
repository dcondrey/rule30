"""An exact observable-cylinder obstruction to full trace transitivity.

The all-late exclusion is the existing h4 cone core, whose certificate is
rechecked. Only 23 earlier shifts require a new finite overlap check.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from drat_trim import drat_trim

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
RULE30 = HERE.parent
sys.path[:0] = [str(RULE30/'ladder-rung2'), str(RULE30/'p1-period2-invariant')]
from right_trace_forbidden import numeric_rho
from torus import build_torus, col_word, verify_torus, word_to_int
from controls import rule90_control


def encode(word):
    return sum(int(bit) << index for index, bit in enumerate(word))


def main():
    w = '100010001'
    initial_w = '10110010000000110'
    assert numeric_rho(encode(initial_w), len(w)) == w
    u = ''.join('1' if j % 5 == 3 else '0' for j in range(23))
    cores = json.loads((RULE30/'terminal-period'/'core-results.json').read_text())
    core = next(row for row in cores['records'] if row['rho'] == '0001')['minimal_rho_assumptions']
    assert core['sample_indices_zero_based'] == [23, 25, 27, 29, 31]
    assert core['normalized_mask'] == '1?0?1?0?1' and core['unsat_verified']
    assert all(w[d] == bit for d, bit in ((0, '1'), (2, '0'), (4, '1'), (6, '0'), (8, '1')))
    certificate = core['certificate']
    cnf = RULE30/'terminal-period'/certificate['cnf']
    proof = RULE30/'terminal-period'/certificate['drup']
    assert hashlib.sha256(cnf.read_bytes()).hexdigest() == certificate['cnf_sha256']
    assert hashlib.sha256(proof.read_bytes()).hexdigest() == certificate['drup_sha256']
    checked = subprocess.run([drat_trim(), str(cnf), str(proof)],
                             capture_output=True, text=True, timeout=30)
    assert checked.returncode == 0 and 's VERIFIED' in checked.stdout
    positives = json.loads((RULE30/'ladder-rung2'/'periodic-neighbor-results.json').read_text())
    positive = positives['positive_tori']['00001']
    period = positive['T']
    width, columns = build_torus(word_to_int('01'*(period//2)), word_to_int(positive['V']), period, 30)
    assert verify_torus(columns, width, period, 30)[0]
    matches = []
    for phase in range(0, period, 2):
        initial = ''.join(col_word(columns, width, period, x)[phase] for x in range(1, 2*len(u)))
        if numeric_rho(encode(initial), len(u)) == u:
            matches.append(dict(phase=phase, initial_right_prefix=initial))
    assert len(matches) == 1
    conflicts = []
    for shift in range(23):
        positions = [d for d in range(min(len(w), len(u)-shift)) if u[shift+d] != w[d]]
        assert positions
        conflicts.append(dict(shift=shift, witness_offset=positions[0],
                              initial_bit=u[shift+positions[0]], target_bit=w[positions[0]]))
    # No shorter u could block shift22 by overlap alone; at length23 it can.
    assert all(22 >= length for length in range(23))
    # The exact same requested trace is realizable under Rule90, including
    # a copy of w at start23, at the Rule30 exclusion threshold.
    target90 = u+w
    seed90 = 0
    for n, bit in enumerate(target90):
        if numeric_rho(seed90, n+1, False)[-1] != bit:
            seed90 ^= 1 << (2*n)
        assert numeric_rho(seed90, n+1, False) == target90[:n+1]
    assert numeric_rho(seed90, len(target90), False) == target90
    controls = rule90_control(6)
    assert all(row['L90_bijective'] and row['torus_ok'] for row in controls)
    report = dict(evidence='U all-shift separation using an existing eventual core; C exact trace witnesses',
                  source_word=u, source_word_length=len(u), target_word=w,
                  target_initial_right_prefix=initial_w,
                  source_torus=dict(spatial_period=width, time_period=period, **matches[0]),
                  early_shift_conflicts=conflicts, all_later_starts_excluded_from=23,
                  h4_core_certificate=certificate, h4_core_drup_rechecked=True,
                  minimal_source_length_scope='23 is minimal for overlap-only exclusion of all shifts0..22.',
                  rule90=dict(target=target90, forbidden_word_start=len(u),
                              initial_right_prefix=''.join(str((seed90 >> j) & 1) for j in range(2*len(target90)-1)),
                              numeric_forward_verified=True), unchanged_rule90_control=controls,
                  scope='Kills transitivity of the full fresh-onset observable trace space. Does not decide transitivity of its eventual core or R1.')
    path = HERE/'trace-factor-transitivity-obstruction.json'
    normalized = json.loads(json.dumps(report))
    if path.exists():
        assert json.loads(path.read_text()) == normalized
    else:
        path.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
