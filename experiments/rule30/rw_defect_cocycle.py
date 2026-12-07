"""Exact source-defect correction, run-dependent erasure, and its limitation.

All-length claims use finite endpoint-machine sections and an induction on
composition length. Short endpoint examples are controls, not a horizon census.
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
from endpoint_section_machine import OUTPUT, SECTION, action, block_section, J, word_step
from rw_homogeneous_source_exclusion import (inverse_restart, inverse_terminal,
                                            morph, peel, power, restart, text_word)


def composed_action(states, word):
    output = []
    for x in word:
        y, states = word_step(states, x)
        output.append(y)
    return tuple(output), states


def inverse_action(state, word):
    result = []
    for y in word:
        x = OUTPUT[state].index(y)
        result.append(x)
        state = SECTION[state][x]
    return tuple(result)


def inverse_J(word):
    result = ()
    for x in reversed(word):
        result = (x,)+inverse_restart(x, result)
    assert J(result) == tuple(word)
    return result


def correction_certificate():
    left = block_section((2, 2, 1, 2, 2))
    right = block_section((2,)*5)
    assert left == ((2, 2, 1, 0, 1), 'BCCCC')
    assert right == ((2,)*5, 'CCCCC')
    assert block_section((0, 2)) == ((0, 1), 'BC')
    assert block_section((2, 2)) == ((2, 2), 'CC')
    assert block_section((1,)) == ((1,), 'B')
    assert block_section((2,)) == ((2,), 'C')
    # These identical symbolic suffix actions prove the identities for all v.
    assert block_section((0, 2))[1]+'CCC' == left[1]
    assert block_section((2, 2))[1]+'CCC' == right[1]
    assert block_section((1,))[1]+'CCCC' == left[1]
    assert block_section((2,))[1]+'CCCC' == right[1]
    return {'left_J_prefix': left[0], 'left_suffix_action': left[1],
            'right_J_prefix': right[0], 'right_suffix_action': right[1],
            'all_suffix_F3': ['02 R2^3(v)', '22 R2^3(v)'],
            'all_suffix_F4': ['1 R2^4(v)', '2 R2^4(v)'],
            'all_suffix_F5': ['R1 R2^4(v)', 'R2^5(v)']}


def run_erasure_certificate():
    assert OUTPUT['C'][2] == 2 and SECTION['C'][2] == 'C'
    flushing = []
    for state in OUTPUT:
        output, following = action(state, (2, 2, 2))
        assert following == 'C'
        flushing.append({'state': state, 'output_on_222': output, 'section': following})
    # A word of k machine states has section C^k after input2^(3k):
    # inductively the inner k-1 states output an arbitrary prefix of length
    # 3(k-1), followed by222, and end in C^(k-1). The remaining state then
    # reads222 from some one of these seven closed states and ends in C.
    assert block_section((1, 2, 2)) == ((1, 3, 0), 'CCC')
    point, residual = (1, 3, 0), ''
    controls = []
    for k in range(17):
        source = (2,)*k+(1, 2, 2)
        prefix, suffix_action = block_section(source)
        assert prefix == (2,)*k+point
        assert suffix_action == residual+'CCC' and len(residual) == k
        _, flushed = composed_action(residual, (2,)*(3*k))
        assert flushed == 'C'*k
        admitted = source+(2,)*(3*k)
        _, final_action = block_section(admitted)
        assert final_action == 'C'*(4*k+3)
        controls.append({'leading_twos': k, 'source_length': 4*k+3,
                         'residual': residual, 'final_suffix_action': final_action})
        point, state = action('C', point)
        residual = state+residual
    _, left = block_section((2, 2, 1, 2, 2, 2, 2))
    _, right = block_section((2,)*7)
    assert left == right == 'C'*7
    return {'closed_states': 7, 'single_state_222_flushes': flushing,
            'composition_flush_all_k': True,
            'general_safe_rule': '2^k 1 2^(3k+2) -> 2^(4k+3), k>=0',
            'iterations_sufficient': '4k+3', 'guard_requirement': 'W begins with the displayed block, which must lie entirely inside W; no arbitrary left-context substitution.',
            'shorter_depth2_rule': '2212222 -> 2222222, at F^7',
            'bounded_symbolic_controls': controls,
            'all_length_proof': 'Induction on composition length from the seven closed states and their common section after222; not extrapolation from these17 controls.'}


def ordered_cocycle_certificate():
    point, residual = (1, 3, 0), ''
    orbit, prefixes = [], ['']
    seen = set()
    while point not in seen:
        seen.add(point)
        following, section = action('C', point)
        orbit.append({'phase': len(orbit), 'input': point, 'output': following,
                      'single_state_section': section})
        residual = section+residual
        prefixes.append(residual)
        point = following
    assert point == (1, 3, 0) and len(orbit) == 16
    assert residual == 'CCCAGBAEBEEBDABC'
    # C^(16a+b)|130 = (C^b)|130 times ((C^16)|130)^a,
    # since C^16 fixes the entire three-symbol point130.
    point, ordered = (1, 3, 0), ''
    for k in range(33):
        a, b = divmod(k, 16)
        assert ordered == prefixes[b]+residual*a
        point, section = action('C', point)
        ordered = section+ordered
    return {'point': (1, 3, 0), 'exact_point_period': 16, 'ordered_orbit': orbit,
            'phase_residuals_T_b': prefixes[:16], 'return_section_L': residual,
            'all_k_ordered_formula': 'T_(16a+b)=T_b L^a, a>=0, 0<=b<16',
            'relative_defect': 'Delta_(16a+b)=T_b L^a C^(-(16a+b))',
            'one_step_cocycle': 'Delta_(k+1)=s_(k mod16) Delta_k C^(-1)',
            'scope': 'Ordered actions on the complete suffix. A periodic point orbit does not make the residual action finite or periodic.'}


def sharp_padding_certificate():
    good = {'A', 'B', 'D', 'G'}
    marker, pieces = (1, 3, 0), {'A': (3, 1, 0), 'B': (1, 2, 0),
                               'D': (1, 2, 0), 'G': (1, 2, 0)}
    expansions = []
    for state, prefix in pieces.items():
        output, following = action(state, marker+(2, 2, 2))
        assert output == prefix+marker and following == 'C'
        expansions.append({'state': state, 'output_on_130222': output,
                           'prefix_H': prefix, 'section': following})
    closure = []
    for state in OUTPUT:
        for prefix in sorted(set(pieces.values())):
            output, following = action(state, prefix)
            assert following in good
            closure.append({'state': state, 'input': prefix, 'section': following})
    # Exact infinite-tail base: C^4(130 2^infinity)=1320130 2^infinity.
    base, remaining = composed_action('CCCC', (1, 3, 0, 2, 2, 2, 2))
    assert base == (1, 3, 2, 0, 1, 3, 0) and remaining == 'CCCC'
    assert action('C', base[:-3])[1] == 'A'
    assert composed_action('DABC', (2, 2, 2, 2))[1] == 'CCCC'
    small = []
    point, residual = (1, 3, 0), ''
    for k in range(5):
        expected = (0, 0, 2, 2, 4)[k]
        current = residual
        obstructions = []
        for length in range(expected):
            distinguishing = [x for x in range(4)
                              if word_step(current, x)[0] != word_step('C'*k, x)[0]]
            assert distinguishing
            obstructions.append({'padding': length, 'section': current,
                                 'first_distinguishing_symbol': distinguishing[0]})
            _, current = word_step(current, 2)
        assert current == 'C'*k
        small.append({'k': k, 'T_k': residual, 'minimum_padding': expected,
                      'smaller_padding_root_obstructions': obstructions})
        point, state = action('C', point)
        residual = state+residual
    controls = []
    point, residual = (1, 3, 0), ''
    for k in range(17):
        padding = (0, 0, 2, 2)[k] if k < 4 else 3*k-8
        tail, section = composed_action(residual, (2,)*padding)
        assert section == 'C'*k
        if k >= 4:
            finite_part = point+tail
            assert finite_part[-3:] == marker and len(finite_part) == 3*k-5
            assert action('C', finite_part[:-3])[1] in good
        source = (2,)*k+(1,)+(2,)*(padding+2)
        assert block_section(source)[1] == 'C'*len(source)
        controls.append({'k': k, 'minimum_padding': padding, 'source_length': len(source)})
        point, state = action('C', point)
        residual = state+residual
    assert block_section((2, 2, 2, 1, 2, 2, 2, 2))[1] == 'C'*8
    finite_witnesses = []
    for k in (4, 5, 6):
        left, right = (2,)*k+(1,)+(2,)*(3*k-6), (2,)*(4*k-5)
        depth = 4*k-6
        assert power(morph, left, depth) == (0,)
        assert power(morph, right, depth) == (2,)
        finite_witnesses.append({'k': k, 'input_length': len(left), 'cutoff': depth,
                                 'left_output': '0', 'right_output': '2'})
    return {'padding_is_minimum_for_all_suffix_identity': True,
            'minimum_definition': 'Least extra j>=0 such that F^(k+3+j)(2^k122 2^j v)=F^(k+3+j)(2^(k+3+j)v) for every finite suffix v. This does not concern later coalescence of one fixed short guarded instance.',
            'minimum_padding_f_k': '0 for k=0,1; 2 for k=2,3; 3k-8 for k>=4',
            'safe_rule': '2^k1 2^(f(k)+2) -> 2^(k+3+f(k)), at F^(k+3+f(k))',
            'new_short_rule': '22212222 -> 22222222, at F^8',
            'base_C4_on_130_2infinity': {'finite_part': base, 'remaining_section': remaining,
                                       'C_section_before_final_130': 'A'},
            'marker_expansions': expansions, 'closure_after_H': closure,
            'small_exact_minima': small, 'bounded_symbolic_controls': controls,
            'one_cell_lower_witness_formula': 'For k>=4: F^(4k-6)(2^k1 2^(3k-6))=0, whereas F^(4k-6)(2^(4k-5))=2.',
            'direct_finite_lower_witness_controls': finite_witnesses,
            'all_k_upper_proof': 'Bootstrap exact T4 padding4; each of k-4 further outer states needs at most3 more twos from any section.',
            'all_k_lower_proof': 'Invariant P130 2^infinity with C|P in{A,B,D,G}; each C application moves its final non2 three positions right. Base k4 and the four expansions plus14 closure checks prove this for every k>=4.',
            'guard_scope': 'Only anchored prefixes wholly inside W. Minimality is for uniform identities on every four-state suffix, not restricted actual RW continuations.'}


def nonuniform_erasure_certificate():
    assert SECTION[SECTION['B'][2]][1] == 'G'
    assert SECTION[SECTION['C'][2]][1] == 'A'
    assert SECTION['G'][3] == 'G' and SECTION['A'][3] == 'A'
    assert OUTPUT['G'][0] != OUTPUT['A'][0]
    records = []
    for h in range(7):
        y = (0,) if h == 0 else ((2, 0) if h == 1 else (2, 1)+(3,)*(h-2)+(0,))
        left = action('B', y)[0]
        right = action('C', y)[0]
        assert left[h] != right[h]
        jv = y
        for _ in range(4):
            jv = inverse_action('C', jv)
        assert composed_action('CCCC', jv)[0] == y
        v = inverse_J(jv)
        left = power(morph, (2, 2, 1, 2, 2)+v, 5+h)
        right = power(morph, (2,)*5+v, 5+h)
        assert len(left) == len(right) == 1 and left != right
        records.append({'further_deletions': h, 'input_to_B_C': text_word(y),
                        'suffix': text_word(v), 'left': text_word(left), 'right': text_word(right)})
    return {'for_every_h_ge_0_some_suffix_differs_after_5_plus_h': True,
            'h_ge_2_symbolic_witness': 'y=21 3^(h-2)0; v=J^-1 C^-4(y)',
            'scope': 'Arbitrary four-state suffixes. The construction does not prove an RW hard-core suffix or terminal12a witness for every h.',
            'bounded_independent_endpoint_controls': records}


def finite_controls():
    controls = []
    suffix = tuple(map(int, '1212121'))
    for left, right, depth in [('22122', '22222', 4), ('222122', '222222', 5)]:
        a = power(morph, tuple(map(int, left))+suffix, depth)
        b = power(morph, tuple(map(int, right))+suffix, depth)
        assert a != b
        controls.append({'left': left, 'right': right, 'suffix': '1212121',
                         'depth': depth, 'left_output': text_word(a), 'right_output': text_word(b),
                         'hard_core_junction_and_terminal_121_preserved': True})
    safe_checks = correction_checks = 0
    for size in range(3):
        for suffix in product(range(4), repeat=size):
            a = (2, 2, 1, 2, 2)+suffix
            b = (2,)*5+suffix
            r3 = power(lambda v: restart(2, v), suffix, 3)
            assert power(morph, a, 3) == (0, 2)+r3
            assert power(morph, b, 3) == (2, 2)+r3
            correction_checks += 2
            assert power(morph, (2, 2, 1, 2, 2, 2, 2)+suffix, 7) == power(morph, (2,)*7+suffix, 7)
            safe_checks += 1
    # The proposed all-2 infinite tail actually coalesces, after seven steps.
    baseline = inverse_terminal((2,)*12)
    cut = inverse_terminal((2, 2, 1, 2, 2)+(2,)*7)
    assert cut[5:] == baseline[5:]
    state = cut[:5]
    orbit = [state]
    for _ in range(7):
        state = peel(state+(baseline[5],))
        orbit.append(state)
    assert state == baseline[:5] and len(set(orbit)) == 8
    return {'guarded_short_controls': controls, 'safe_rule_endpoint_controls': safe_checks,
            'correction_identity_endpoint_controls': correction_checks,
            'all_two_tail_first_five_cut_states': list(map(text_word, orbit)),
            'all_two_tail_coalesces_after': 7}


def main():
    out = {'correction': correction_certificate(), 'run_erasure': run_erasure_certificate(),
           'ordered_cocycle': ordered_cocycle_certificate(),
           'sharp_padding': sharp_padding_certificate(),
           'nonuniform_erasure': nonuniform_erasure_certificate(), 'finite_controls': finite_controls(),
           'scope': 'All-length source-prefix identities and a sufficient run-dependent guarded reduction. No complete source normalization, RW separator, frontier mortality, or period-two exclusion is proved.',
           'source_sha256': {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in (Path(__file__), MACHINE/'endpoint_section_machine.py',
                                       MACHINE/'core_craig_morph.py', MACHINE/'dyadic_periodicity_analyzer.py',
                                       HERE/'rw_homogeneous_source_exclusion.py')}}
    (HERE/'rw-defect-cocycle.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps({'proved_general_rule': out['run_erasure']['general_safe_rule'],
                      'sharp_rule': out['sharp_padding']['safe_rule'],
                      'minimum_padding': out['sharp_padding']['minimum_padding_f_k'],
                      'ordered_cocycle': out['ordered_cocycle']['all_k_ordered_formula'],
                      'shorter_depth2_rule': out['run_erasure']['shorter_depth2_rule'],
                      'symbolic_k_controls': len(out['run_erasure']['bounded_symbolic_controls']),
                      'endpoint_controls': out['finite_controls'], 'scope': out['scope']}, indent=2))


if __name__ == '__main__':
    main()
