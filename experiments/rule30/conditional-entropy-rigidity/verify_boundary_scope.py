"""Independent finite controls for the boundary-family scope refinement.

Claim card
----------
Domain: the singleton empirical laws mu_T, 2 <= T <= 32, on actual Rule 30
rows (with Rule 90 as a support-edge control); all sites -2 <= i <= T+2.
The checker builds exact full-right-tail fibers before deriving selected
conditional probabilities and their strict-majority labels. A finite fair
product law is a separate label-zero control, with ties retained exactly.

A second check sums the proposed single-reset certificate bound using
rational arithmetic. It audits only that certificate's geometric union
bound, not failure of actual coupling, mixing, or existence/ergodicity of
an invariant measure. The latter refinement has a written proof using
extreme invariant laws of a compact Feller kernel and the stationary
Markov-chain ergodicity theorem; no finite computation establishes it.

Default output is a temporary receipt. A repository receipt requires the
expected final report SHA, preventing premature source fingerprinting.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def scalar_step(row, rule):
    if not row:
        return set()
    return {
        i for i in range(min(row)-1, max(row)+2)
        if (rule >> (4*(i-1 in row)+2*(i in row)+(i+1 in row))) & 1
    }


def rows_through(max_time, rule):
    rows = [{0}]
    packed = 1
    for t in range(max_time):
        row = scalar_step(rows[-1], rule)
        if rule == 30:
            packed = (packed << 2) ^ ((packed << 1) | packed)
        elif rule == 90:
            packed = (packed << 2) ^ packed
        else:
            raise ValueError(rule)
        decoded = {j-(t+1) for j in range(packed.bit_length()) if (packed >> j)&1}
        assert row == decoded
        assert max(row) == t+1 and min(row) == -(t+1)
        rows.append(row)
    return rows


def empirical_label_controls():
    law_site_cases = 0
    conditional_fibers = 0
    selected_probability_checks = 0
    tie_checks = 0
    fixed_window_checks = 0
    tie_witness = None
    windows = [(-2, 0), (1,), (0, 1, 2), (2, 3, 4), (-2, -1, 0, 1, 2, 3, 4)]
    for rule in (30, 90):
        rows = rows_through(31, rule)
        for T in range(2, 33):
            labels = {t: {} for t in range(T)}
            for i in range(-2, T+3):
                # Full tails are finite sets; no conditioning window is truncated.
                fibers = defaultdict(list)
                for t, row in enumerate(rows[:T]):
                    fibers[tuple(j for j in sorted(row) if j > i)].append(t)
                law_site_cases += 1
                conditional_fibers += len(fibers)
                for times in fibers.values():
                    g = Fraction(sum(i in rows[t] for t in times), len(times))
                    for t in times:
                        k = g if i in rows[t] else 1-g
                        observed = int(k > Fraction(1, 2))
                        expected = int(i != max(t, 1))
                        assert observed == expected
                        if i < 0 or i >= T or t > i:
                            predicted_k = Fraction(1)
                        elif t == i:
                            predicted_k = Fraction(1, i+1)
                        else:
                            predicted_k = Fraction(i, i+1)
                        assert k == predicted_k
                        labels[t][i] = observed
                        selected_probability_checks += 1
                        if k == Fraction(1, 2):
                            assert i == 1 and t in (0, 1)
                            assert observed == 0 and int(k >= Fraction(1, 2)) == 1
                            tie_checks += 1
                            if rule == 30 and T == 2 and t == 0:
                                tie_witness = {'T': T, 'site': i, 'times': times,
                                               'selected_probability': str(k),
                                               'strict_label': observed,
                                               'wrong_nonstrict_label': 1}
            for window in windows:
                numerator = sum(any(labels[t][i] == 0 for i in window) for t in range(T))
                predicted = len(set(window) & set(range(2, T))) + 2*int(1 in window)
                assert numerator == predicted
                assert Fraction(numerator, T) <= Fraction(sum(i >= 2 for i in set(window)) + 2*int(1 in window), T)
                fixed_window_checks += 1
        # T=1 has no tie and no minority event: every observed symbol is certain.
        for i in range(-2, 4):
            fibers = defaultdict(list)
            for row in rows[:1]:
                fibers[tuple(j for j in sorted(row) if j > i)].append(row)
            for fiber in fibers.values():
                g = Fraction(sum(i in row for row in fiber), len(fiber))
                for row in fiber:
                    k = g if i in row else 1-g
                    assert k == 1 and int(k > Fraction(1, 2)) == 1
    assert tie_witness is not None
    return {
        'rules': [30, 90], 'T_range': [2, 32], 'sites': '-2 through T+2',
        'law_site_cases': law_site_cases, 'conditional_fibers': conditional_fibers,
        'selected_probability_checks': selected_probability_checks,
        'exact_half_ties': tie_checks, 'finite_window_law_checks': fixed_window_checks,
        'tie_witness': tie_witness,
        'label_formula': 'L_i(row_t)=0 exactly when i=max(t,1), for T>=2',
        'T1_control': 'all labels one',
    }


def fair_label_controls():
    # Independent fair product input; every finite right suffix fiber is balanced.
    width = 7
    words = list(product((0, 1), repeat=width))
    fibers_checked = 0
    labels_checked = 0
    for i in range(width):
        fibers = defaultdict(list)
        for word in words:
            fibers[word[i+1:]].append(word)
        for fiber in fibers.values():
            g = Fraction(sum(word[i] for word in fiber), len(fiber))
            assert g == Fraction(1, 2)
            fibers_checked += 1
            for word in fiber:
                k = g if word[i] else 1-g
                assert int(k > Fraction(1, 2)) == 0
                labels_checked += 1
    return {'width': width, 'fair_words': len(words), 'balanced_fibers': fibers_checked,
            'zero_label_checks': labels_checked,
            'scope': 'Finite product controls; the full fair law has the same constant reverse kernel.'}


def reset_union_bound(p, m):
    q = p**9
    r = (m+1)//2
    return q**r * (2 if m % 2 else 1+q) / (1-q)


def certificate_bound_controls():
    cases = 0
    finite_sum_checks = 0
    values = []
    for p in (Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)):
        q = p**9
        for m in range(1, 9):
            exact = reset_union_bound(p, m)
            bound = 2*q**((m+1)//2)/(1-q)
            assert 0 < exact <= bound
            # Split at d=2K: the remaining series is exactly q^K times itself.
            for K in (1, 2, 3):
                prefix = sum((p**(9*((m+d+1)//2)) for d in range(2*K)), Fraction(0))
                assert exact == prefix + q**K*exact
                finite_sum_checks += 1
            assert reset_union_bound(p, m+2) == q*exact
            assert reset_union_bound(p, m+1) < exact
            cases += 1
            if m in (1, 2, 7, 8):
                values.append({'p': str(p), 'm': m, 'sum': str(exact)})
    return {
        'rational_cases': cases, 'geometric_splits': finite_sum_checks,
        'formula_even_m': 'q^(m/2)*(1+q)/(1-q)',
        'formula_odd_m': '2*q^((m+1)/2)/(1-q)', 'q': 'p^9',
        'two_width_ratio': 'S_(m+2)/S_m=p^9', 'examples': values,
        'scope': 'Only the union bound for the proposed one-reset capture-and-erosion certificate; no failure of actual coupling is asserted.'
    }


def boundary_scope_controls():
    return {'status': 'PASS', 'empirical_labels': empirical_label_controls(),
            'fair_labels': fair_label_controls(),
            'single_reset_certificate_bound': certificate_bound_controls(),
            'scope': 'Exact finite and rational controls. The ergodic invariant-law refinement is a separate written theorem, not certified by these computations.'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write-receipt', action='store_true')
    parser.add_argument('--report-sha')
    args = parser.parse_args()
    result = boundary_scope_controls()
    if args.write_receipt:
        report = HERE/'RESULTS-BOUNDARY-COUPLING.md'
        if not args.report_sha or sha(report) != args.report_sha:
            parser.error('--report-sha must match the frozen report before writing the repository receipt')
        sources = [report, Path(__file__), HERE/'RESULTS.md',
                   ROOT/'experiments/rule30/nonstationary-entropy-rigidity/RESULTS.md',
                   ROOT/'experiments/rule30/one-way-rise-wave/RESULTS-PERIODIC-DRIVE-INVASION.md']
        result['source_sha256'] = {str(p.relative_to(ROOT)): sha(p) for p in sources}
        output = HERE/'boundary-scope-verification.json'
    else:
        output = Path('/tmp/rule30-boundary-scope-verification.json')
    output.write_text(json.dumps(result, indent=2, sort_keys=True)+'\n')
    print(json.dumps({'status': result['status'],
                      'selected_probability_checks': result['empirical_labels']['selected_probability_checks'],
                      'exact_half_ties': result['empirical_labels']['exact_half_ties'],
                      'finite_window_law_checks': result['empirical_labels']['finite_window_law_checks'],
                      'fair_zero_label_checks': result['fair_labels']['zero_label_checks'],
                      'rational_bound_cases': result['single_reset_certificate_bound']['rational_cases'],
                      'receipt': str(output)}))


if __name__ == '__main__':
    main()
