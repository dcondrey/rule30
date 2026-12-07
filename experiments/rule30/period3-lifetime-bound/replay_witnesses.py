"""Replay the census witnesses independently of the C code.
For each K in the merged table: tau(R(argmax_v)) by the word dual, and by the
integer wall map from r(v) (constructed digit by digit with the branch forced);
for each max_delta witness v d: tau(R(vd)) - tau(R(v)). Also checks
3(K+B(K)) <= L(3K) <= 3(K+B(K))+2 against tp3-termination-signature/census-24.json.
Usage: uv run python replay_witnesses.py census-28-merged.txt
"""
import ast
import json
import sys
from pathlib import Path

sys.argv += ['0']
from verify_integer import R, word_tau, run, accepts, H  # noqa: E402


def r_of(v):
    """Integer r(v) < 8^K whose first K macros accept with history v."""
    r = 0
    for k in range(len(v)):
        hits = [r + q * 8 ** k for q in range(8)
                if accepts(r + q * 8 ** k, k + 1) and run(r + q * 8 ** k)[k] == v[k]]
        assert len(hits) == 1, (v, k, hits)
        r = hits[0]
    return r


rows = [l.split() for l in open(sys.argv[1]).read().splitlines()[1:]]
table = {}
for row in rows:
    K, B = int(row[0]), int(row[1])
    v = tuple(map(int, row[3].strip('.')))
    table[K] = B
    t_word = word_tau(R(v))
    r = r_of(v)
    t_int = len(run(r)) - K
    assert t_word == t_int == B, (K, t_word, t_int, B)
    dmax, dv = int(row[5]), tuple(map(int, row[6].strip('.')))
    delta = word_tau(R(dv)) - word_tau(R(dv[:-1]))
    assert delta == dmax, (K, delta, dmax)
    print(f'K={K} B={B} word={t_word} int={t_int} r(v)={r} delta_witness={delta} '
          f'parent_tau={word_tau(R(dv[:-1]))}')
census = json.loads(Path(__file__).resolve().parent.parent.joinpath(
    'tp3-termination-signature', 'census-24.json').read_text())
for run_ in census['runs']:
    if run_['rule'] == 30 and run_['schedule'] == '011' and run_['phase'] == 0:
        lofn = run_['L_of_n']
        lofn = ast.literal_eval(lofn) if isinstance(lofn, str) else lofn
        L = {e['n']: e['L'] for e in lofn}
for K in range(1, 9):
    lo, hi = 3 * (K + table[K]), 3 * (K + table[K]) + 2
    assert lo <= L[3 * K] <= hi, (K, L[3 * K], lo, hi)
    print(f'n={3*K} L={L[3*K]} in [{lo},{hi}]')
