"""Rule30-only necessary nonzero eventual-centre condition.

With centre eventually zero, r'=r OR s2 is nondecreasing, hence r and
the zero-set mask are eventually constant. A Rule30 countermodel must
therefore have a one on its eventual centre period. Exact axis endpoint
left-projections, not arbitrary unvisited states, specify that tail.
"""
from direct_dfa_general_observation import composed
from direct_dfa_observation import _record_clause


def add_nonzero_tail_prune(synth, record):
    assert synth.rule == 30, 'This monotonicity prune is specific to Rule30 OR.'
    assert synth.period >= 2 and synth.period & (synth.period-1) == 0, \
        'This endpoint schema requires a power-of-two lookup period; odd factors need a residue lift.'
    if not record['pre_final_pairs']:
        return []  # The complete aperiodicity predicate already rejects this axis.
    size = record['states']
    guards = [-synth.axis_size_selectors[size]]
    guards += [-synth.delta[q][2*d][target] for q, row in enumerate(record['delta'])
               for d, target in enumerate(row)]
    states = {pair['states'][0] for pair in record['endpoint_pairs']}
    visited = set()
    for phase in range(synth.period):
        for q in states:
            for bit in range(synth.period.bit_length()-2, 0, -1):
                q = record['delta'][q][phase >> bit & 1]
            visited.add((phase, q))
    fresh = []
    _record_clause(synth, fresh, *guards, *(composed(synth, p, q, 0) for p, q in sorted(visited)))
    return sorted(fresh)
