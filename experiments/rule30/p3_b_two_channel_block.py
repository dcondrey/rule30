"""Exact two-channel blocking of B squared with fixed chronological carriers.

The complete reachable 16-symbol local table proves one dyadic marked-query
reduction. Four tiny exact seed-ray certificates expose feedback between
the channels. No family census or asymptotic closure is asserted.
"""
from __future__ import annotations

import hashlib
import json
from math import gcd, lcm
from pathlib import Path

from p3_itinerary_repeat_transduction import oracle_step


def split(a, b):
    return (a >> 1)+2*(b & 1), (a & 1)+2*(b >> 1)


def unsplit(p, q):
    return (q & 1)+2*(p & 1), (p >> 1)+2*(q >> 1)


def following(digit):
    return 0 if digit == 0 else 1 if digit == 1 else 2


def macro_equations(state, p, q):
    s, t = state
    p0, p1, q0, q1 = p & 1, p >> 1, q & 1, q >> 1
    eps = lambda u: int(u != 0)
    high = lambda u: int(u == 2)
    a0 = q0 ^ eps(s)
    a1 = p0 ^ (high(s) | q0)
    q0_out = a0 ^ eps(t)
    p0_out = a1 ^ (high(t) | a0)
    s1, t1 = following(a0+2*a1), following(q0_out+2*p0_out)
    b0 = p1 ^ eps(s1)
    b1 = q1 ^ (high(s1) | p1)
    p1_out = b0 ^ eps(t1)
    q1_out = b1 ^ (high(t1) | b0)
    return p0_out+2*p1_out, q0_out+2*q1_out, (
        following(b0+2*b1), following(p1_out+2*q1_out))


def macro_serial(state, p, q):
    out = []
    for digit in unsplit(p, q):
        successors = []
        for old in state:
            digit, nxt = oracle_step(old, digit)
            successors.append(nxt)
        out.append(digit)
        state = tuple(successors)
    return *split(*out), state


def local_certificate():
    states, seen, rows = [(1, 1)], {(1, 1): 0}, []
    for state in states:
        edges = []
        image = []
        for p in range(4):
            for q in range(4):
                actual = macro_equations(state, p, q)
                assert actual == macro_serial(state, p, q)
                pp, qq, nxt = actual
                changed = macro_equations(state, p, q ^ 2)
                assert changed[0] == pp and changed[1] == qq ^ 2
                assert (qq & 1) == (q & 1) ^ int(state[0] != 0) ^ int(state[1] != 0)
                if state == (1, 1):
                    assert pp == (p+1) % 4
                    assert qq == q ^ (2*((1 ^ (q & 1))*(1 ^ (p & 1) ^ (p >> 1))))
                if nxt not in seen:
                    seen[nxt] = len(states)
                    states.append(nxt)
                image.append(pp+4*qq)
                edges.append({'P': p, 'Q': q, 'P_next': pp, 'Q_next': qq,
                              'next_carrier': seen[nxt]})
        assert sorted(image) == list(range(16))
        p_perms = [[macro_equations(state, p, q0)[0] for p in range(4)]
                   for q0 in range(2)]
        assert all(sorted(perm) == list(range(4)) for perm in p_perms)
        rows.append({'carrier': list(state), 'P_permutations_by_Q_low': p_perms, 'edges': edges})
    root_orbit = []
    p = q = 0
    for _ in range(4):
        root_orbit.append([p, q])
        pp, qq, _ = macro_equations((1, 1), p, q)
        assert pp == (p+1) % 4
        assert qq == q ^ (2*((1 ^ (q & 1))*(1 ^ (p & 1) ^ (p >> 1))))
        p, q = pp, qq
    assert (p, q) == (0, 0)
    assert root_orbit == [[0, 0], [1, 2], [2, 2], [3, 2]]
    return {'initial_carrier_index': 0, 'states': rows,
            'checked_symbol_edges': 16*len(rows), 'actual_root_phase_cycle': root_orbit}


def zero_ray(exponent):
    state = (1,)*exponent
    seen, rows = {}, []
    while state not in seen:
        assert len(rows) < 64
        seen[state] = len(rows)
        digit, nxt = 0, []
        for old in state:
            digit, new = oracle_step(old, digit)
            nxt.append(new)
        rows.append({'carrier': list(state), 'output_digit': digit, 'next_carrier': nxt})
        state = tuple(nxt)
    mu, period = seen[state], len(rows)-seen[state]
    return {'B_exponent': exponent, 'rows': rows, 'transient': mu, 'state_period': period,
            'output_prefix': [row['output_digit'] for row in rows[:mu]],
            'output_period': [row['output_digit'] for row in rows[mu:]],
            'local_digit_steps': len(rows)*exponent}


def ray_digit(ray, index):
    prefix, period = ray['output_prefix'], ray['output_period']
    return prefix[index] if index < len(prefix) else period[(index-len(prefix)) % len(period)]


def pattern_digit(pattern, index):
    prefix, period = pattern
    return prefix[index] if index < len(prefix) else period[(index-len(prefix)) % len(period)]


def field_certificate(ray, p_pattern, q_pattern):
    # A pair sampler of a (mu,period) ray is periodic after ceil(mu/2),
    # with period dividing period/gcd(period,2). Check one entire common
    # period after both proposed and proved transient bounds.
    transient = (ray['transient']+1)//2
    period = ray['state_period']//gcd(ray['state_period'], 2)
    start = max(transient, len(p_pattern[0]), len(q_pattern[0]))
    cycle = lcm(period, len(p_pattern[1]), len(q_pattern[1]))
    for j in range(start+cycle):
        p, q = split(ray_digit(ray, 2*j), ray_digit(ray, 2*j+1))
        assert p == pattern_digit(p_pattern, j)
        assert q == pattern_digit(q_pattern, j)
    return {'macro_time': ray['B_exponent']//2, 'P': p_pattern, 'Q': q_pattern,
            'proved_transient_bound': transient, 'proved_period_multiple': period,
            'finite_comparison_length': start+cycle}


def phase_slaving_witness():
    # Only eight original bits are needed. Original B is triangular:
    # higher bits never influence this prefix. All32 updates are charged.
    bits = [0]*8
    for _ in range(32):
        bits = [bits[j] ^ ((bits[j-1] if j else 0) |
                          (bits[j-2] if j >= 2 else 0)) ^ int(j == 0)
                for j in range(8)]
    raw = sum(bit << j for j, bit in enumerate(bits))
    assert raw == 128
    encoded, updates = [], 0
    for j in range(4):
        encoded.append(bits[0]+2*bits[1])
        if j < 3:
            bits = [bits[i+2] ^ (bits[i+1] | bits[i]) for i in range(len(bits)-2)]
            updates += len(bits)
    assert encoded == [0, 0, 0, 2] and updates == 12
    fields = [split(*encoded[2*j:2*j+2]) for j in range(2)]
    assert fields == [(0, 0), (0, 2)]
    return {'actual_macro_times': [0, 16], 'shared_root_phase_mod4': 0,
            'also_shared_time_phase_mod16': 0, 'original_B_exponent': 32,
            'original_B_zero_mod256': raw, 'itinerary_B_zero_first4_digits': encoded,
            'common_first2_P_digits': [0, 0], 'Q_first2_at_time0': [0, 0],
            'Q_first2_at_time16': [0, 2], 'charged_original_binary_updates': 256,
            'charged_itinerary_binary_updates': updates,
            'arbitrary_lookahead_excluded': False}


def verify():
    assert oracle_step(1, 0) == (1, 1)
    assert split(1, 1) == (2, 1)
    for p in range(4):
        for q in range(4):
            assert split(*unsplit(p, q)) == (p, q)
    local = local_certificate()
    rays = [zero_ray(n) for n in (2, 4, 6, 8)]
    patterns = [(([], [1]), ([], [2])),
                (([], [2]), ([], [2])),
                (([], [3, 1]), ([], [2, 3])),
                (([0], [1, 3]), ([0, 1], [3, 0]))]
    fields = [field_certificate(ray, *pattern) for ray, pattern in zip(rays, patterns)]
    # Actual root prefixes in macro rows1 and4 reach exactly the same BC
    # carrier; the following blocks have P=1 and different low(Q).
    _, _, first_carrier = macro_equations((1, 1), 1, 2)
    _, _, fourth_carrier = macro_equations((1, 1), 0, 0)
    assert first_carrier == fourth_carrier == (1, 2)
    first = macro_equations(first_carrier, 1, 2)
    fourth = macro_equations(fourth_carrier, 1, 1)
    assert first[0] == 2 and fourth[0] == 3
    feedback = {'carrier': [1, 2], 'position': 1,
                'actual_macro_time1': {'P': 1, 'Q': 2, 'P_next': first[0]},
                'actual_macro_time4': {'P': 1, 'Q': 1, 'P_next': fourth[0]}}
    # A quotient retaining only(P,Q_low) cannot identify the hidden-Q_high
    # successors: they have a length-one distinguishing continuation.
    quotient_traces = []
    for q_initial in (0, 2):
        pp, qq, nxt = macro_equations((1, 1), 0, q_initial)
        p2, q2, final = macro_equations(nxt, 0, 0)
        quotient_traces.append({'input_blocks': [[0, q_initial], [0, 0]],
                                'first_retained_output': [pp, qq & 1],
                                'middle_carrier': list(nxt),
                                'second_retained_output': [p2, q2 & 1],
                                'final_carrier': list(final)})
    assert quotient_traces[0]['first_retained_output'] == quotient_traces[1]['first_retained_output'] == [1, 0]
    assert quotient_traces[0]['second_retained_output'] == [1, 0]
    assert quotient_traces[1]['second_retained_output'] == [0, 1]
    # The two tail patterns prove these facts at every j>=2, not just at
    # the few representative indices: both have period2 there.
    for j in (2, 3):
        assert pattern_digit(patterns[2][0], j) == pattern_digit(patterns[3][0], j)
        assert pattern_digit(patterns[2][1], j) != pattern_digit(patterns[3][1], j)
        error = pattern_digit(patterns[3][0], j) ^ ray_digit(rays[1], j)
        assert error == pattern_digit(([0], [2, 3]), j)
    assert pattern_digit(patterns[3][0], 0) ^ ray_digit(rays[1], 0) == 0
    assert pattern_digit(patterns[3][0], 1) ^ ray_digit(rays[1], 1) == 2
    return {'parity_seed_fields': {'even_exponent': [0, 0], 'odd_exponent': [2, 1],
                                   'constant_B_zero_digit': 1,
                                   'constant_B_zero_loop_state': 1},
            'complete_local_certificate': local, 'actual_seed_ray_certificates': rays,
            'actual_two_channel_patterns': fields,
            'actual_P_feedback_witness': feedback,
            'three_bit_projection_failure': {'fine_inputs': [0, 8], 'traces': quotient_traces,
                                             'actual_seed_ancestry_asserted': False},
            'actual_same_phase_causal_Q_slaving_failure': phase_slaving_witness(),
            'actual_Q_autonomy_obstruction': {'equal_input_Q_macro_times': [1, 2],
                                             'equal_input_Q': [[], [2]],
                                             'unequal_successor_Q': [[[], [2]], [[], [2, 3]]]},
            'actual_local_Q_slaving_obstruction': {'macro_times': [3, 4],
                                                  'P_tails_equal_from': 1,
                                                  'Q_tails_unequal_from': 2,
                                                  'root_or_time_phase_allowed_in_claim': False},
            'actual_Pi_only_bulk_error': {'macro_time': 4, 'error_pattern': [[0], [2, 3]]},
            'charged_seed_ray_digit_steps': sum(ray['local_digit_steps'] for ray in rays)}


def main():
    here = Path(__file__).resolve()
    result = {'schema': 'rule30.p3-b-two-channel-block.v1', 'verification': verify(),
              'scope': 'Exact single dyadic blocking retains two coupled fields. It halves the marked time and spatial index while changing to a16-symbol rule. No all-scale closed family or amortized complexity bound is proved; phase-aware channel slaving is not excluded.',
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, here.with_name('p3_itinerary_repeat_transduction.py'))}}
    here.with_name('p3-b-two-channel-block.json').write_text(json.dumps(result, indent=2)+'\n')
    v = result['verification']
    print(json.dumps({'status': 'PASS',
                      'reachable_carriers': len(v['complete_local_certificate']['states']),
                      'complete_local_edges': v['complete_local_certificate']['checked_symbol_edges'],
                      'actual_seed_ray_digit_steps': v['charged_seed_ray_digit_steps'],
                      'same_phase_control_binary_steps': 268}, indent=2))


if __name__ == '__main__':
    main()
