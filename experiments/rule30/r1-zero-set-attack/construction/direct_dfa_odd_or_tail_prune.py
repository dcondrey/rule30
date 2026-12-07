"""Rule30-only nonzero-centre-tail necessity for lifted odd-phase catalogs."""
from direct_dfa_general_observation import composed


def tail_composed_sites(record):
    axis = record['axis']
    odd, low = record['odd_modulus'], record['low_bits']
    assert odd % 2 == 1 and low >= 1
    assert record['period'] == odd*(1 << low)
    sites = set()
    for endpoint in record['exact']['pairs']:
        source, residue = divmod(endpoint['states'][0], odd)
        assert 0 <= source < len(axis)
        for suffix in range(1 << low):
            q = source
            for bit in range(low-1, 0, -1):
                q = axis[q][(suffix >> bit) & 1]
            sites.add(((1 << low)*residue+suffix, q))
    assert sites
    return sorted(sites)


def add_odd_or_tail_prune(synth, records):
    assert synth.rule == 30
    before = set(synth.cnf.clauses)
    witness_sites = 0
    for record in records:
        assert record['period'] == synth.period
        size = record['axis_states']
        guards = [-synth.axis_size_selectors[size]]
        guards.extend(-synth.delta[q][2*bit][target]
                      for q, row in enumerate(record['axis']) for bit, target in enumerate(row))
        sites = tail_composed_sites(record)
        synth.cnf.add(*guards, *(composed(synth, phase, q, 0) for phase, q in sites))
        witness_sites += len(sites)
    return dict(records=len(records), witness_sites=witness_sites,
                fresh_clauses=len(synth.cnf.clauses)-len(before))
