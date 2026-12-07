"""A leading defect immediately before another defect is absorbable.

This targets the gap the defect-cocycle note leaves open: "shorter or
interrupted runs can retain a nontrivial ordered correction" (source_file
RESULTS-rw-defect-cocycle.md). It finds a first class of interrupted
(two-defect) sources that DOES reduce. The k>=2, zero-padding case is now
a uniform all-length proof (U), not just a finite certificate: see
`pure_run_closed_form` and `all_k_induction` below, and section 3 of
RESULTS-rw-interrupted-defect-absorption.md for the argument in prose.
The k=0,1 boundary cases remain finite exact certificates (C).
"""
import hashlib
from itertools import product
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MACHINE = HERE/'p1-period2-invariant'
sys.path.insert(0, str(MACHINE))
from endpoint_section_machine import OUTPUT, SECTION, action, block_section, J
from rw_homogeneous_source_exclusion import (BOUNDARY, PHI, inverse_terminal, morph,
                                              peel, power, terminal, text_word)

K_RANGE = range(2, 26)
K0_SEARCH_CAP = 20
K1_SEARCH_CAP = 20


def threshold_certificate():
    """Sharp minimal padding g(k) after "1 2^k 1" for section-equality with "2 2^k 1"."""
    def sec(w):
        return block_section(w)[1]

    def sharp(k, cap):
        for pad in range(cap):
            w1 = (1,) + (2,)*k + (1,) + (2,)*pad
            w2 = (2,) + (2,)*k + (1,) + (2,)*pad
            if sec(w1) == sec(w2):
                return pad
        raise AssertionError(f'no absorption found for k={k} within cap={cap}')

    g0 = sharp(0, K0_SEARCH_CAP)
    g1 = sharp(1, K1_SEARCH_CAP)
    assert g0 == 5 and g1 == 1
    assert sec((1, 1, 2, 2, 2, 2)) != sec((2, 1, 2, 2, 2, 2)), 'g(0)=5 must be sharp, not loose'
    assert sec((1, 2, 1)) != sec((2, 2, 1)), 'g(1)=1 must be sharp, not loose'
    zero_padding = []
    for k in K_RANGE:
        w1, w2 = (1,) + (2,)*k + (1,), (2,) + (2,)*k + (1,)
        assert sec(w1) == sec(w2), f'k={k} lemma failed at zero padding'
        zero_padding.append(k)
    return {'g_0': g0, 'g_1': g1, 'zero_padding_confirmed_for_k': zero_padding,
            'k_ge_2_needs_no_trailing_padding': True}


def arbitrary_suffix_controls():
    """The section match is proved for every future symbol, not just further 2s.

    block_section's second return value is exact: matching sections proves
    F^{k+2}(1 2^k 1 v) = F^{k+2}(2^{k+1} 1 v) for every finite four-state v,
    because the whole point of the section string is that it is what any
    longer continuation acts on. This direct-evaluation sweep is a control
    on that claim, not the proof of it.
    """
    checks = 0
    for k in (2, 3, 5, 8, 13):
        depth = k + 2
        for size in range(4):
            for v in product(range(4), repeat=size):
                a = power(morph, (1,) + (2,)*k + (1,) + v, depth)
                b = power(morph, (2,)*(k+1) + (1,) + v, depth)
                assert a == b, (k, v, a, b)
                checks += 1
    return {'k_values_checked': [2, 3, 5, 8, 13], 'suffix_sizes_checked': [0, 1, 2, 3],
            'four_state_suffix_symbols_checked': checks,
            'claim': 'F^(k+2)(1 2^k 1 v) = F^(k+2)(2^(k+1) 1 v) for every four-state v, k>=2'}


def chaining_controls():
    """The lemma applies wherever the pattern occurs, not just at the front."""
    hits = 0
    for a in range(2, 6):
        for b in range(2, 6):
            w1 = (1,) + (2,)*a + (1,) + (2,)*b + (1,)
            w2 = (2,)*(a+1) + (1,) + (2,)*b + (1,)
            assert block_section(w1)[1] == block_section(w2)[1]
            hits += 1
    return {'three_defect_words_checked': hits,
            'claim': 'The leftmost defect-gap-defect pattern reduces regardless of what follows,'
                     ' since the lemma holds for arbitrary suffix v.'}


def pure_run_closed_form():
    """morph(2^n) = 2^(n-1) for every n>=1: the all-2 background is a fixed point.

    Proof. BOUNDARY[2]=1, PHI[2][1]=2, PHI[1][2]=1 (checked below): a 2-cycle.
    By induction on height in `inverse_terminal`'s recursion, `older` and
    `newer` stay constant tuples alternating 1,2 (base: older=(BOUNDARY[2],..)
    =(1,..), newer=(PHI[2][BOUNDARY[2]],..)=(2,..); step: current=PHI[older]
    [newer] is constant since older,newer are). So inverse_terminal(2^n)
    alternates 1,2,1,2,... for every n. Hence peel(inverse_terminal(2^n)),
    which reads adjacent pairs (1,2) and (2,1) through PHI[1][2]=1 and
    PHI[2][1]=2, is again the alternating sequence, of length n-1 -- exactly
    inverse_terminal(2^(n-1)). Since `terminal` is verified to be the exact
    inverse of `inverse_terminal` (its own internal assertion), terminal of
    that equals 2^(n-1) exactly. QED.
    """
    assert BOUNDARY[2] == 1 and PHI[2][1] == 2 and PHI[1][2] == 1
    for n in range(1, 15):
        alt = tuple(1 if j % 2 == 0 else 2 for j in range(n))
        assert inverse_terminal((2,)*n) == alt, n
        if n >= 2:
            assert peel(inverse_terminal((2,)*n)) == inverse_terminal((2,)*(n-1)), n
        assert morph((2,)*n) == (2,)*(n-1), n
    return {'boundary_2': 1, 'phi_2_1': 2, 'phi_1_2': 1,
            'closed_form': 'inverse_terminal(2^n)_j = 1 if j even else 2',
            'consequence': 'morph(2^n) = 2^(n-1) for every n>=1', 'checked_n': list(range(1, 15))}


def all_k_induction():
    """The full k>=2 absorption lemma, proved for every k, not just a tested range.

    `inverse_terminal(w)[h]` depends only on `w[0..h]` (immediate from its
    recursive definition: height-h entries at position j come from height
    h-1 and h-2 entries at position j+1, so by induction the dependency set
    of entry (h,j) is contained in {j,...,j+h}). Comparing the length-(k+1)
    words 2^k1 and 2^(k+1): they agree on positions 0..k-1, differing only
    at the last position k. So their inverse_terminal outputs agree on
    entries 0..k-1 (locality), hence their length-k `peel`s (which read
    adjacent pairs) agree on entries 0..k-2, hence their length-k `terminal`
    outputs (built left to right, entry j from cut[0..j] only) agree on
    entries 0..k-2. For k>=2, position 0 is in that range, so
    morph(2^k 1)[0] = morph(2^(k+1))[0] = 2 (pure_run_closed_form). Combined
    with J(2^k1)_0 = 2^k1[0] = 2, J(2^k 1) begins (2,2) for EVERY k>=2. Since
    state C is a fixed point of input 2 and B,C both reach C after two 2s,
    the leading-symbol choice (1 vs 2) is absorbed for every k>=2, proving
    the lemma of `threshold_certificate` for all k, not just k<=25.
    """
    assert SECTION['C'][2] == 'C', 'state C must be a fixed point of input 2'
    assert action('B', (2, 2))[1] == 'C' and action('C', (2, 2))[1] == 'C'
    locality = []
    for k in range(1, 12):
        a, b = inverse_terminal((2,)*k+(1,)), inverse_terminal((2,)*(k+1))
        assert a[:-1] == b[:-1], k
        locality.append(k)
        j = J((2,)*k+(1,))
        if k >= 2:
            assert j[:2] == (2, 2), f'J(2^{k} 1) does not begin 2,2: {j}'
    return {'fixed_point_of_2_is_state_C': True, 'B_and_C_sync_to_C_after_two_2s': True,
            'locality_agree_except_last_checked_k': locality,
            'proved': 'J(2^k 1) begins (2,2) for every k>=2, hence the absorption lemma at'
                      ' zero padding holds for every k>=2, not only the checked range.'}


def main():
    out = {'threshold': threshold_certificate(),
           'arbitrary_suffix': arbitrary_suffix_controls(),
           'chaining': chaining_controls(),
           'pure_run_closed_form': pure_run_closed_form(),
           'all_k_induction': all_k_induction(),
           'scope': 'U for k>=2 at zero padding: proved for every k, not a tested range, via'
                    ' pure_run_closed_form + all_k_induction (locality of inverse_terminal/peel'
                    '/terminal, plus the pure-2 background being a fixed point). C (exact finite'
                    ' certificates) for the boundary cases k=0 (needs padding 5) and k=1 (needs'
                    ' padding 1) and for arbitrary_suffix/chaining, which are checked over a'
                    ' finite range as controls on the k>=2 proof, not proofs themselves. Says'
                    ' nothing about defects separated by more than one intervening defect at'
                    ' once, or about the full RW/DLP hard-core source language.',
           'source_sha256': {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in (Path(__file__), MACHINE/'endpoint_section_machine.py',
                                        MACHINE/'core_craig_morph.py',
                                        MACHINE/'dyadic_periodicity_analyzer.py',
                                        HERE/'rw_homogeneous_source_exclusion.py')}}
    (HERE/'rw-interrupted-defect-absorption.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({'g_0': out['threshold']['g_0'], 'g_1': out['threshold']['g_1'],
                       'k_ge_2_needs_no_padding': out['threshold']['k_ge_2_needs_no_trailing_padding'],
                       'zero_padding_k_range': [min(out['threshold']['zero_padding_confirmed_for_k']),
                                                 max(out['threshold']['zero_padding_confirmed_for_k'])],
                       'arbitrary_suffix_checks': out['arbitrary_suffix']['four_state_suffix_symbols_checked'],
                       'scope': out['scope']}, indent=2))


if __name__ == '__main__':
    main()
