"""Exact diagonal block composition and small singleton seam obstructions.

No prefix dataset or complexity fit is produced. The longest directed control
ends at time 28. Arbitrary-driver checks enumerate only 32 and 128 local
histories to prove the length-one/two coupled-summary closure statement.
"""
import hashlib
import itertools
import json
from pathlib import Path


def literal_rows(last_time):
    """Independent scalar rule-30 truth table, in ordinary spatial coordinates."""
    rows = [{0: 1}]
    for t in range(last_time):
        old = rows[-1]
        following = {}
        for x in range(-t-1, t+2):
            key = 4*old.get(x-1, 0)+2*old.get(x, 0)+old.get(x+1, 0)
            following[x] = (30 >> key) & 1
        rows.append(following)
    return rows


def diagonal(rows, k, t):
    return rows[t].get(k-t, 0)


def affine_compose(later, earlier):
    p, q = later
    r, s = earlier
    return p*r, p*s ^ q


def affine_from_drivers(u, v):
    action = (1, 0)
    for left, middle in zip(u, v):
        action = affine_compose((1 ^ middle, left ^ middle), action)
    return action


def affine_last_reset(u, v):
    reset = [j for j, bit in enumerate(v) if bit]
    if not reset:
        return 1, sum(u) % 2
    j = reset[-1]
    return 0, 1 ^ (sum(u[j:]) % 2)


def affine(rows, k, a, length):
    return affine_from_drivers(
        [diagonal(rows, k-2, t) for t in range(a, a+length)],
        [diagonal(rows, k-1, t) for t in range(a, a+length)])


def joint_from_drivers(u, v):
    """Full action on two adjacent unknown bits; list indexed by 2*x+y."""
    action = []
    for z in range(4):
        x, y = divmod(z, 2)
        for left, middle in zip(u, v):
            x, y = ((1 ^ middle)*x ^ left ^ middle,
                    (1 ^ x)*y ^ middle ^ x)
        action.append(2*x+y)
    return tuple(action)


def joint(rows, k, a, length):
    return joint_from_drivers(
        [diagonal(rows, k-2, t) for t in range(a, a+length)],
        [diagonal(rows, k-1, t) for t in range(a, a+length)])


def joint_compose(later, earlier):
    return tuple(later[value] for value in earlier)


def endpoints(rows, columns, a, length):
    return tuple(diagonal(rows, k, t)
                 for t in (a, a+length) for k in columns)


def witness_record(rows, first, second, kind):
    def record(spec):
        k, a, length = spec
        if kind == 'affine':
            key = (affine(rows, k-1, a, length), affine(rows, k, a, length),
                   endpoints(rows, (k-1, k), a, length))
            following = affine(rows, k+1, a, length)
        else:
            key = (joint(rows, k-1, a, length), joint(rows, k, a, length),
                   endpoints(rows, (k-1, k, k+1), a, length))
            following = joint(rows, k+1, a, length)
        traces = {str(h): ''.join(str(diagonal(rows, h, t))
                                 for t in range(a, a+length+1))
                  for h in range(k-3, k+3)}
        return {'k': k, 'a': a, 'length': length, 'summary_key': key,
                'next_action': following, 'actual_diagonal_traces': traces}
    left, right = record(first), record(second)
    assert left['summary_key'] == right['summary_key']
    assert left['next_action'] != right['next_action']
    return {'kind': kind, 'first': left, 'second': right}


def complete_short_joint_closure(length):
    """All consistent three-column seams under arbitrary two left drivers.

    The finite input domain is U,V in {0,1}^length and three initial bits.
    Injectivity of the saved key is stronger than well-defined next action.
    """
    seen = {}
    for bits in itertools.product((0, 1), repeat=2*length+3):
        u, v = bits[:length], bits[length:2*length]
        a, b, c = bits[-3:]
        aa, bb, cc = [a], [b], [c]
        for left, middle in zip(u, v):
            a, b, c = ((1 ^ middle)*a ^ left ^ middle,
                       (1 ^ a)*b ^ middle ^ a,
                       (1 ^ b)*c ^ a ^ b)
            aa.append(a)
            bb.append(b)
            cc.append(c)
        key = (joint_from_drivers(u, v), joint_from_drivers(v, aa[:-1]),
               (aa[0], bb[0], cc[0], aa[-1], bb[-1], cc[-1]))
        next_action = joint_from_drivers(aa[:-1], bb[:-1])
        assert key not in seen
        seen[key] = (bits, next_action)
    assert len(seen) == 1 << (2*length+3)
    records = [{'key': key, 'driver_and_start_bits': value[0],
                'next_action': value[1]} for key, value in sorted(seen.items())]
    return {'length': length, 'complete_histories': len(seen),
            'all_keys_distinct': True, 'lookup_records': records}


def verify():
    rows = literal_rows(28)
    recurrence_checks = 0
    for t in range(28):
        for k in range(2*(t+1)+1):
            u, v, x = (diagonal(rows, h, t) for h in (k-2, k-1, k))
            assert diagonal(rows, k, t+1) == (1 ^ v)*x ^ u ^ v
            recurrence_checks += 1
    maps = tuple(itertools.product((0, 1), repeat=2))
    for f, g, h in itertools.product(maps, repeat=3):
        assert affine_compose(f, affine_compose(g, h)) == affine_compose(affine_compose(f, g), h)
    reset_checks = 0
    for length in range(5):
        for bits in itertools.product((0, 1), repeat=2*length):
            u, v = bits[:length], bits[length:]
            assert affine_from_drivers(u, v) == affine_last_reset(u, v)
            reset_checks += 1
    composition_checks = 0
    for k, a, length in ((6, 4, 2), (7, 4, 2), (17, 9, 2), (17, 13, 2),
                         (3, 6, 3), (8, 6, 3), (29, 16, 4), (29, 24, 4)):
        for split in range(length+1):
            assert affine(rows, k, a, length) == affine_compose(
                affine(rows, k, a+split, length-split), affine(rows, k, a, split))
            assert joint(rows, k, a, length) == joint_compose(
                joint(rows, k, a+split, length-split), joint(rows, k, a, split))
            composition_checks += 1
    affine_witness = witness_record(rows, (6, 4, 2), (7, 4, 2), 'affine')
    affine_same_k = witness_record(rows, (17, 9, 2), (17, 13, 2), 'affine')
    joint_witness = witness_record(rows, (3, 6, 3), (8, 6, 3), 'joint')
    joint_same_k = witness_record(rows, (29, 16, 4), (29, 24, 4), 'joint')
    # Same entering bit of the next as-yet-unsummarized diagonal, but different
    # actual departing bit: the first joint witness concerns the actual seed.
    assert diagonal(rows, 5, 6) == diagonal(rows, 10, 6) == 0
    assert (diagonal(rows, 5, 9), diagonal(rows, 10, 9)) == (1, 0)
    # The stronger controls retain k and block phase a modulo length.
    for witness in (affine_same_k, joint_same_k):
        a, b = witness['first'], witness['second']
        assert a['k'] == b['k'] and a['length'] == b['length']
        assert a['a'] % a['length'] == b['a'] % b['length']
    return {'literal_truth_table_recurrence_checks': recurrence_checks,
            'affine_associativity_cases': 64, 'last_reset_formula_cases': reset_checks,
            'directed_block_split_checks_per_summary_type': composition_checks,
            'affine_minimal_length_witness': affine_witness,
            'affine_same_diagonal_and_phase_witness': affine_same_k,
            'joint_minimal_length_witness': joint_witness,
            'joint_same_diagonal_and_phase_witness': joint_same_k,
            'complete_short_joint_closure': [complete_short_joint_closure(length) for length in (1, 2)],
            'largest_control_time': 28,
            'scope': 'Exact finite identities and explicit singleton witnesses. No orbit census, asymptotic quotient-size claim, or P3 lower bound.'}


def main():
    result = {'verification': verify(),
              'proved': ['Exact four-element affine time-block monoid with a last-reset formula.',
                         'The proposed overlapping affine spatial-summary closure fails already at block length two on the singleton orbit.',
                         'Overlapping complete two-bit actions plus seam endpoints close for lengths one and two, but fail at length three on the singleton orbit.'],
              'not_proved': ['Failure of all finite-width or query-specific summaries.',
                             'A faster algorithm for constructing the required block actions.',
                             'Any lower bound for unrestricted singleton-center computation.'],
              'source_sha256': {Path(__file__).name: hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}}
    output = Path(__file__).with_name('p3-aggregate-affine-blocks.json')
    output.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'artifact': str(output),
                      'largest_control_time': 28, 'complete_local_histories': 160,
                      'singleton_collisions': 4}, indent=2))


if __name__ == '__main__':
    main()
