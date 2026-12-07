"""Exact periodic-bulk certificate against a specific P3 pair decimation.

The hypothesis keeps the leading C and maps each subsequent pair to one
letter, seeking a factor-two space/time recursion on actual constant-C
cores. Its bulk failure persists outside every fixed end seam. This does
not exclude finite-state decoders, nonlocal quotients, or observable-only
recursions. The only product cycles have 16 and 64 states.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_dyadic_sections import CHILDREN, state_value, word_value
from p3_query_cone_rewrite import literal_core


# An input generator acts on the current low-two-bit prefix residue.
# Its section after those two bits is independent of the generator label.
NEXT = {'A': (0, 3, 2, 1), 'B': (1, 2, 3, 0), 'C': (3, 2, 1, 0)}
EMIT = 'ABCC'


def letter_step(letter, residue):
    return EMIT[residue], NEXT[letter][residue]


def bulk_cycle(depth):
    """D^depth(C^infinity), D=drop_first(section00), by a finite pipeline."""
    states = [0]*depth
    skip = [True]*depth

    def feed():
        letter = 'C'
        for j in range(depth):
            if letter is None:
                return None
            letter, states[j] = letter_step(letter, states[j])
            if skip[j]:
                skip[j] = False
                letter = None
        return letter

    startup = []
    for _ in range(depth):
        assert feed() is None
        startup.append({'states': tuple(states), 'pending_deletions': tuple(skip)})
    assert not any(skip)
    initial = tuple(states)
    seen, transitions = {}, []
    while tuple(states) not in seen:
        before = tuple(states)
        seen[before] = len(transitions)
        letter = feed()
        transitions.append({'before': before, 'output': letter, 'after': tuple(states)})
        assert len(transitions) <= 4**depth
    preperiod = seen[tuple(states)]
    assert preperiod == 0 and tuple(states) == initial
    period = ''.join(row['output'] for row in transitions)
    return {'depth': depth, 'startup': startup, 'initial_cycle_state': initial,
            'preperiod': preperiod, 'period_length': len(period), 'period': period,
            'complete_cycle': transitions}


def boundary(word):
    low = word_value(word, 0) & 3
    return {'a': low & 1, 'b': low >> 1}


def actual_trajectory(length, steps, use_q):
    word = 'C'*length
    result = [{'step': 0, 'word': word, 'boundary': boundary(word)}]
    for j in range(steps):
        word = literal_core(word, use_q)
        result.append({'step': j+1, 'word': word, 'boundary': boundary(word)})
    return result


def verify():
    local = []
    for letter in 'ABC':
        for residue in range(4):
            output, following = letter_step(letter, residue)
            # Independent original binary-section recursion and integer action.
            assert output == CHILDREN[CHILDREN[letter][residue & 1]][residue >> 1]
            assert following == state_value(letter, residue) & 3
            local.append({'letter': letter, 'residue': residue,
                          'output': output, 'following': following})
    short, long = bulk_cycle(3), bulk_cycle(6)
    assert short['period'] == 'CACABCCCBCBCCAAA'
    assert long['period'] == 'CBCCBCBCBCABCBCACACACBCABCBCBCBCBCCBCBCCABCBCBCBCBCCCBCBCCAAAAAA'
    assert short['period_length'] == 16 and long['period_length'] == 64

    def pair_target(position):
        pair = ''.join(long['period'][(2*position+offset) % 64] for offset in (1, 2))
        target = short['period'][(position+1) % 16]
        return pair, target

    conflicts = []
    for phase_modulus in (1, 2, 4, 8):
        seen = {}
        found = None
        for position in range(32):
            pair, target = pair_target(position)
            key = pair, position % phase_modulus
            if key in seen and seen[key][1] != target:
                earlier, old_target = seen[key]
                found = {'phase_modulus': phase_modulus, 'first_pair_position': earlier,
                         'second_pair_position': position, 'common_pair': pair,
                         'common_phase': position % phase_modulus,
                         'first_required_letter': old_target, 'second_required_letter': target,
                         'repetition_shift_in_pair_positions': 32}
                break
            seen[key] = position, target
        assert found is not None
        # Translating both positions by 32 repeats every retained datum.
        for position in (found['first_pair_position'], found['second_pair_position']):
            assert pair_target(position) == pair_target(position+32)
            assert position % phase_modulus == (position+32) % phase_modulus
        conflicts.append(found)
    # This one fixed-depth control does not refute all finite position phases.
    phase16 = {}
    for position in range(32):
        pair, target = pair_target(position)
        key = pair, position % 16
        assert key not in phase16 or phase16[key] == target
        phase16[key] = target

    finite_controls = []
    for use_q in (False, True):
        long_rows = actual_trajectory(17, 6, use_q)
        short_rows = actual_trajectory(9, 3, use_q)
        fine, coarse = long_rows[-1]['word'], short_rows[-1]['word']
        # Exactly L-r letters are independent of the appended boundary history.
        assert fine[:11] == long['period'][:11]
        assert coarse[:6] == short['period'][:6]
        assert fine[3:5] == fine[7:9] == 'CB'
        assert (coarse[2], coarse[4]) == ('C', 'B')
        finite_controls.append({'operator': 'Q' if use_q else 'R',
                                'fine_trajectory': long_rows, 'coarse_trajectory': short_rows,
                                'conflicting_pair_positions': [1, 3],
                                'target_letters': ['C', 'B'],
                                'global_boundaries_retained': True})
    # The smaller plain-code contradiction occurs along a single actual Q pair
    # of trajectories; it is not a fresh completion or a freely chosen seam.
    fine = actual_trajectory(5, 4, True)
    coarse = actual_trajectory(3, 2, True)
    assert fine[2]['word'] == 'CBCCB' and fine[4]['word'] == 'CBCCC'
    assert coarse[1]['word'] == 'CAC' and coarse[2]['word'] == 'CBC'
    assert fine[2]['word'][1:3] == fine[4]['word'][1:3] == 'BC'
    plain_failure = {'fine_width': 5, 'coarse_width': 3,
                     'fine_trajectory': fine, 'coarse_trajectory': coarse,
                     'pair_position': 0, 'common_pair': 'BC',
                     'coarse_times': [1, 2], 'required_letters': ['A', 'B']}
    # A held-out terminal-only discriminator. Here t=k, so this does not
    # assume a commuting projection at intermediate times.
    terminal_fine = actual_trajectory(33, 32, True)
    terminal_coarse = actual_trajectory(17, 16, True)
    u, v = terminal_fine[-1]['word'], terminal_coarse[-1]['word']
    assert u == 'CBCCCACBCCBCBCBCCABCBCCBCAACBCCBC'
    assert v == 'CBCCCACBCCBCBCCAB'
    assert boundary(u) == boundary(v) == {'a': 1, 'b': 0}
    terminal_conflicts = []
    for modulus, first, second, wanted, seam in ((2, 4, 6, ('A', 'B'), 4),
                                                (4, 5, 9, ('C', 'B'), 5)):
        assert u[2*first+1:2*first+3] == u[2*second+1:2*second+3] == 'CB'
        assert first % modulus == second % modulus
        assert (v[first+1], v[second+1]) == wanted
        assert seam <= first <= 15-seam and seam <= second <= 15-seam
        terminal_conflicts.append({'phase_modulus': modulus, 'pair_positions': [first, second],
                                   'common_pair': 'CB', 'required_letters': wanted,
                                   'end_seam_width_already_avoided_in_pairs': seam})
    terminal_failure = {'k': 16, 'fine_trajectory': terminal_fine,
                        'coarse_trajectory': terminal_coarse,
                        'common_final_boundary': {'a': 1, 'b': 0},
                        'conflicts': terminal_conflicts,
                        'scope': 'Terminal-only word projection fails for these pair codes; the two final root observables happen to agree, so no scalar-query law is refuted by this witness.'}
    return {'complete_local_transition_table': local,
            'short_bulk_cycle': short, 'long_bulk_cycle': long,
            'phase_annotated_bulk_conflicts': conflicts,
            'phase16_conflict_at_this_fixed_depth': False,
            'actual_boundary_retaining_controls': finite_controls,
            'small_plain_block_code_failure': plain_failure,
            'terminal_only_projection_failure': terminal_failure,
            'largest_literal_fine_core_width': 33, 'largest_fine_core_steps': 32,
            'complete_product_cycle_transitions': 80}


def main():
    here = Path(__file__).resolve()
    result = {'schema': 'rule30.p3-core-decimation-pairs.v1',
              'verification': verify(),
              'refuted_hypothesis': 'Keep the leading C and apply one pair-to-letter code, with optional position phase modulo1,2,4,8, to obtain the half-width half-time constant-C core outside fixed end seams. The chosen code may depend on shared global boundary/time/width data.',
              'scope': 'All fixed seam widths are excluded for the commuting static block-code class, using repeated interior conflicts and prefix locality. A separate terminal-only word witness excludes phase2/4 codes outside four/five-pair seams. A sequential finite-state decoder, more extensive local context, a larger phase, or an observable-only recursion is not excluded.',
              'all_length_proof': 'See RESULTS-p3-core-decimation-pairs.md. Finite-state cycle closure proves the periodic infinite bulk exactly; actual finite R/Q cores agree through L-r letters after r steps.',
              'sublinear_algorithm_proved': False,
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, here.with_name('p3_dyadic_sections.py'),
                                             here.with_name('p3_query_cone_rewrite.py'))}}
    output = here.with_name('p3-core-decimation-pairs.json')
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'artifact': str(output),
                      'cycle_transitions': 80,
                      'phase_conflicts': result['verification']['phase_annotated_bulk_conflicts'],
                      'largest_fine_core_width': 33, 'largest_fine_core_steps': 32}, indent=2))


if __name__ == '__main__':
    main()
