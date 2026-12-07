"""Decoder probes for the complementary field Q of the two-channel blocking.

Fields: (P^(L), Q^(L)) = S(B^(2L)(0)), split by equation (1) of
RESULTS-p3-b-two-channel-block.md, from the exact zero ray whose state cycle
is closed by capped_zero_ray.

1. Tail periods (verify): per macro time L, the minimal tail periods p of P
   and q of Q. Within one ray every function of L is constant in j, so a
   decoder Q_j = D(P window of fixed radius, tau(L)) repeats with period
   dividing p in the tail. Kill: q does not divide p at some L. This cannot
   see spatial phase, causal/prefix decoders, or cross-time collisions.

2. Phase collisions (phase_collision_table): at the macro times where (1)
   fires, search tail positions of one ray for equal (window, time info,
   j mod m) with unequal Q, separating time information from spatial phase.

3. Pooled natural class (pooled_natural_class), pre-registered 2026-09-18
   before its first run. Decoder input: centered P window of radius w (with a
   boundary marker before j=0), j mod s, L mod t, for w in {0,1,3},
   s in {4,8}, t in {4,16,64}; pooled over L=0..80 and every position from
   j=0 to two tail periods past the transient. Kill: one key requiring two
   different Q values. Collisions with both points inside the query cone
   j<=L are reported separately. Calibration, required before any reading:
   the L=0 and L=16 fields must reproduce section 4's prefixes (P 00 and 00,
   Q 00 and 02), which that section derived from the original binary
   generator rather than this automaton, and setting w=0, s=4, t=16 must
   report that pair as a collision. A setting with no collision is evidence
   for a decoder only if it has many repeated keys; with few, it is key
   uniqueness, not decodability.

4. Supplied-L class (within_ray_cone_collisions), pre-registered 2026-09-18
   before its first run. Within one ray L is fixed, so a collision there
   refutes D(P window radius w, j mod s, any function of L), including the
   full L at any cost. Kill: within one ray, two positions j, j' <= L (both
   inside the query cone) with equal radius-w window, equal j mod s and
   unequal Q, for w in 0..4, s in {4,8,16}, L=1..80. Power is reported as
   in-cone within-ray repeated keys; a setting without repeats says nothing.

5. Longer rays (within_ray_cone_long), pre-registered 2026-09-18 before its
   first run. The kill of 4 for w in {3,4,5}, s in {4,16}, L=1..2000, with
   rays generated incrementally by one B pass per step on a fixed prefix.
   That generator must reproduce macro_fields exactly for L<=80 before any
   reading. Collision rates among repeats are compared with the independence
   baseline 1 - sum of squared in-cone Q frequencies. A rate well below it,
   with no collisions at some radius, would be evidence for a decoder there.
   Positive control, added after the first run: a synthetic target equal to
   the digit sum mod 4 of the radius-2 P window, compared by the same loop,
   must give zero collisions at every radius >= 3.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_b_two_channel_block import split
from p3_itinerary_repeat_transduction import oracle_step

CAP = 2000
MAX_MACRO_TIME = 80
TAIL_MARGIN = 8
BOUNDARY = -1


def capped_zero_ray(exponent, cap=CAP):
    state = (1,)*exponent
    seen, rows = {}, []
    while state not in seen:
        if len(rows) >= cap:
            return None
        seen[state] = len(rows)
        digit, nxt = 0, []
        for old in state:
            digit, new = oracle_step(old, digit)
            nxt.append(new)
        rows.append(digit)
        state = tuple(nxt)
    mu, period = seen[state], len(rows)-seen[state]
    return {'B_exponent': exponent, 'transient': mu, 'state_period': period,
            'output_prefix': rows[:mu], 'output_period': rows[mu:]}


def ray_digit(ray, index):
    prefix, period = ray['output_prefix'], ray['output_period']
    return prefix[index] if index < len(prefix) else period[(index-len(prefix)) % len(period)]


def field(ray, macro_len):
    return [split(ray_digit(ray, 2*j), ray_digit(ray, 2*j+1)) for j in range(macro_len)]


def minimal_period(sequence, start):
    """Smallest d>=1 such that sequence[j]==sequence[j+d] for all j>=start
    within the sampled window; sequence must already extend two full
    candidate periods past start for this to be trustworthy."""
    tail = sequence[start:]
    n = len(tail)
    for d in range(1, n//2+1):
        if all(tail[j] == tail[j+d] for j in range(n-d)):
            return d
    return None


def probe_macro_time(L):
    exponent = 2*L
    ray = capped_zero_ray(exponent)
    if ray is None:
        return None
    macro_transient = (ray['transient']+1)//2
    macro_period_bound = ray['state_period']
    macro_len = macro_transient+4*macro_period_bound+4
    pairs = field(ray, macro_len)
    p_seq = [pq[0] for pq in pairs]
    q_seq = [pq[1] for pq in pairs]
    p_period = minimal_period(p_seq, macro_transient)
    q_period = minimal_period(q_seq, macro_transient)
    if p_period is None or q_period is None:
        return {'macro_time': L, 'resolved': False}
    return {'macro_time': L, 'resolved': True, 'p_period': p_period, 'q_period': q_period,
            'p_period_is_multiple_of_q_period': p_period % q_period == 0}


def macro_fields(L, extra):
    ray = capped_zero_ray(2*L)
    transient = (ray['transient']+1)//2
    pairs = field(ray, transient+TAIL_MARGIN+extra+1)
    return [p for p, _ in pairs], [q for _, q in pairs], transient


def window(P, j, w):
    return tuple(P[j+d] if j+d >= 0 else BOUNDARY for d in range(-w, w+1))


def phase_collision_table(macro_times, radii=(0, 3, 10), extra=200):
    time_keys = {'none': lambda L: 0, 'L mod 4': lambda L: L % 4, 'full L': lambda L: L}
    table = []
    for L in macro_times:
        P, Q, transient = macro_fields(L, extra)
        for time_name, time_key in time_keys.items():
            for space_mod in (1, 2, 4):
                row = {'macro_time': L, 'time_info': time_name, 'spatial_modulus': space_mod,
                       'collides_at_radius': {}}
                for w in radii:
                    seen, collides = {}, False
                    for j in range(transient+w, len(P)-w):
                        key = (window(P, j, w), time_key(L), j % space_mod)
                        if seen.setdefault(key, Q[j]) != Q[j]:
                            collides = True
                            break
                    row['collides_at_radius'][w] = collides
                table.append(row)
    return table


def pooled_natural_class():
    radii, space_mods, time_mods = (0, 1, 3), (4, 8), (4, 16, 64)
    rays = {L: macro_fields(L, max(radii)) for L in range(MAX_MACRO_TIME+1)}
    P0, Q0, _ = rays[0]
    P16, Q16, _ = rays[16]
    calibration = {'L0_P': P0[:2], 'L0_Q': Q0[:2], 'L16_P': P16[:2], 'L16_Q': Q16[:2]}
    assert calibration == {'L0_P': [0, 0], 'L0_Q': [0, 0], 'L16_P': [0, 0], 'L16_Q': [0, 2]}, calibration
    settings = []
    for w in radii:
        for s in space_mods:
            for t in time_mods:
                values = {}
                samples = 0
                for L, (P, Q, transient) in rays.items():
                    for j in range(transient+TAIL_MARGIN+1):
                        key = (window(P, j, w), j % s, L % t)
                        values.setdefault(key, {}).setdefault(Q[j], []).append((L, j))
                        samples += 1
                repeated = sum(1 for v in values.values() if sum(map(len, v.values())) > 1)
                cross_time = sum(1 for v in values.values()
                                 if len({L for pts in v.values() for L, _ in pts}) > 1)
                colliding = [(k, v) for k, v in values.items() if len(v) > 1]
                in_cone = [(k, v) for k, v in colliding
                           if sum(1 for pts in v.values() if any(j <= L for L, j in pts)) > 1]
                witness = None
                if colliding:
                    k, v = min(colliding, key=lambda kv: max(pts[0][1] for pts in kv[1].values()))
                    witness = {'window': list(k[0]), 'j_mod': k[1], 'L_mod': k[2],
                               'points_by_Q': {str(q): pts[:2] for q, pts in sorted(v.items())}}
                settings.append({'radius': w, 'spatial_modulus': s, 'time_modulus': t,
                                 'samples': samples, 'distinct_keys': len(values),
                                 'repeated_keys': repeated, 'cross_time_repeated_keys': cross_time,
                                 'colliding_keys': len(colliding),
                                 'colliding_keys_inside_query_cone': len(in_cone),
                                 'first_witness': witness})
    anchor = next(r for r in settings if (r['radius'], r['spatial_modulus'], r['time_modulus']) == (0, 4, 16))
    key = ((P0[1],), 1 % 4, 0 % 16)
    assert key == ((P16[1],), 1 % 4, 16 % 16) and Q0[1] != Q16[1]
    assert anchor['colliding_keys'] > 0
    return {'calibration_section4_prefixes': calibration,
            'calibration_collision_reproduced': True, 'settings': settings}


def within_ray_cone_collisions(radii=range(5), space_mods=(4, 8, 16)):
    rays = {L: macro_fields(L, max(radii)) for L in range(1, MAX_MACRO_TIME+1)}
    rows = []
    for w in radii:
        for s in space_mods:
            repeated, collisions, witness = 0, 0, None
            for L, (P, Q, _) in rays.items():
                seen = {}
                for j in range(L+1):
                    key = (window(P, j, w), j % s)
                    if key in seen:
                        repeated += 1
                        if Q[seen[key]] != Q[j]:
                            collisions += 1
                            if witness is None:
                                witness = {'macro_time': L, 'positions': [seen[key], j],
                                           'window': list(key[0]), 'Q': [Q[seen[key]], Q[j]]}
                    else:
                        seen[key] = j
            rows.append({'radius': w, 'spatial_modulus': s,
                         'in_cone_within_ray_repeats': repeated,
                         'in_cone_within_ray_collisions': collisions, 'first_witness': witness})
    return rows


OUT = [[oracle_step(state, digit)[0] for digit in range(4)] for state in range(3)]
NEXT = [oracle_step(1, (out-1) % 4)[1] for out in range(4)]


def incremental_rays(max_macro_time, extra):
    """Yields (L, P, Q) for L=1..max_macro_time with P and Q through j=L+extra,
    applying B once per step to a fixed fine-digit prefix of B^N(0)."""
    width = 2*(max_macro_time+extra)+2
    row = [0]*width
    for n in range(1, 2*max_macro_time+1):
        state = 1
        for idx in range(width):
            out = OUT[state][row[idx]]
            row[idx] = out
            state = NEXT[out]
        if n % 2 == 0:
            L = n//2
            pairs = [split(row[2*j], row[2*j+1]) for j in range(L+extra+1)]
            yield L, [p for p, _ in pairs], [q for _, q in pairs]


def within_ray_cone_long(max_macro_time=2000, radii=(3, 4, 5), space_mods=(4, 16)):
    pad = max(radii)
    stats = {(w, s): [0, 0, None] for w in radii for s in space_mods}
    control_collisions = {(w, s): 0 for w in radii for s in space_mods}
    q_counts = [0]*4
    checked = 0
    for L, P, Q in incremental_rays(max_macro_time, pad):
        if L <= MAX_MACRO_TIME:
            P_ref, Q_ref, _ = macro_fields(L, pad)
            n = L+pad+1
            assert (P[:n], Q[:n]) == (P_ref[:n], Q_ref[:n]), f'incremental ray mismatch at L={L}'
            checked += 1
        for j in range(L+1):
            q_counts[Q[j]] += 1
        padded = bytes([4]*pad + P)
        control = [sum(padded[pad+j-2:pad+j+3]) % 4 for j in range(L+1)]
        for (w, s), acc in stats.items():
            seen = {}
            for j in range(L+1):
                key = (padded[pad+j-w:pad+j+w+1], j % s)
                first = seen.get(key)
                if first is None:
                    seen[key] = j
                    continue
                acc[0] += 1
                if control[first] != control[j]:
                    control_collisions[(w, s)] += 1
                if Q[first] != Q[j]:
                    acc[1] += 1
                    if acc[2] is None:
                        acc[2] = {'macro_time': L, 'positions': [first, j],
                                  'window': list(key[0]), 'Q': [Q[first], Q[j]]}
    assert checked == MAX_MACRO_TIME
    assert not any(control_collisions.values()), control_collisions
    total = sum(q_counts)
    baseline = 1-sum((c/total)**2 for c in q_counts)
    rows = [{'radius': w, 'spatial_modulus': s, 'in_cone_within_ray_repeats': rep,
             'in_cone_within_ray_collisions': col,
             'collision_rate': col/rep if rep else None, 'first_witness': wit}
            for (w, s), (rep, col, wit) in stats.items()]
    return {'max_macro_time': max_macro_time, 'generator_matches_reference_through_L': checked,
            'positive_control_collisions': sum(control_collisions.values()),
            'in_cone_Q_frequencies': [c/total for c in q_counts],
            'independence_baseline': baseline, 'settings': rows}


def verify():
    results = [probe_macro_time(L) for L in range(1, MAX_MACRO_TIME+1)]
    resolved = [r for r in results if r and r['resolved']]
    assert resolved, 'no macro time resolved within the transient/period cap'
    unresolved = [L for L, r in zip(range(1, MAX_MACRO_TIME+1), results)
                  if r is None or not r['resolved']]
    violations = [r['macro_time'] for r in resolved if not r['p_period_is_multiple_of_q_period']]
    return {'swept_macro_times': list(range(1, MAX_MACRO_TIME+1)),
            'unresolved_macro_times': unresolved,
            'per_macro_time': resolved, 'tail_period_violations': violations,
            'phase_collisions_at_violations': phase_collision_table(violations),
            'pooled_natural_class': pooled_natural_class(),
            'supplied_L_within_ray_cone': within_ray_cone_collisions(),
            'supplied_L_within_ray_cone_long': within_ray_cone_long()}


def main():
    here = Path(__file__).resolve()
    v = verify()
    result = {'schema': 'rule30.p3-two-channel-period-divisibility.v2', 'verification': v,
              'scope': 'Tail-period and collision probes on the actual zero orbit. The tail '
                       'witness refutes fixed-radius window decoders given any time '
                       'information but no spatial phase; spatial phase mod 4 removes every '
                       'tail collision. The pooled test covers one blocking level only; no '
                       'decoder is constructed.',
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, here.with_name('p3_b_two_channel_block.py'),
                                             here.with_name('p3_itinerary_repeat_transduction.py'))}}
    here.with_name('p3-two-channel-period-divisibility-probe.json').write_text(
        json.dumps(result, indent=2)+'\n')
    pooled = v['pooled_natural_class']['settings']
    print(json.dumps({'tail_period_violations': v['tail_period_violations'],
                      'pooled_settings': [{k: r[k] for k in ('radius', 'spatial_modulus', 'time_modulus',
                                                              'repeated_keys', 'cross_time_repeated_keys',
                                                              'colliding_keys',
                                                              'colliding_keys_inside_query_cone')}
                                          for r in pooled]}, indent=1))


if __name__ == '__main__':
    main()
