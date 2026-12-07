"""Independent canonical-axis count/record audit and endpoint cross-checks."""
from collections import Counter
from functools import lru_cache
import gzip
import hashlib
import itertools
import json
from pathlib import Path

from direct_dfa_check import HERE
from verify_direct_dfa_lean import independent_endpoints, axis_value


def independent_count(states, base):
    @lru_cache(None)
    def count(position, discovered):
        if position == base*states:
            return int(discovered == states)
        if position//base >= discovered:
            return 0
        answer = discovered*count(position+1, discovered)
        if discovered < states:
            answer += count(position+1, discovered+1)
        return answer
    return count(1, 1)


def run():
    source = HERE.parents[1] / 'r1-isolated-column' / 'canonical-axis-b2-N5-T4.jsonl.gz'
    manifest = json.loads(source.with_suffix('.manifest.json').read_text())
    digest = hashlib.sha256()
    counts, endpoint_checks = Counter(), Counter()
    seen = set()
    witness_checks = pre_final_checks = 0
    with gzip.open(source, 'rb') as stream:
        for line in stream:
            digest.update(line)
            record = json.loads(line)
            size = record['states']
            delta = tuple(tuple(row) for row in record['delta'])
            assert len(delta) == size and delta[0][0] == 0 and all(len(row) == 2 for row in delta)
            assert delta not in seen
            seen.add(delta)
            discovery = {0}
            for q, row in enumerate(delta):
                assert q in discovery
                for target in row:
                    assert 0 <= target < size
                    if target not in discovery:
                        assert target == len(discovery)
                        discovery.add(target)
            assert len(discovery) == size
            pairs = set()
            for pair in record['endpoint_pairs']:
                a, b = pair['states']
                n = pair['witness']
                assert n >= record['H']
                assert axis_value(delta, n) == a
                assert axis_value(delta, n+record['P']) == b
                pairs.add((a, b))
                witness_checks += 1
            expected = sorted({(p, min(delta[a][p//2], delta[b][p//2]),
                                   max(delta[a][p//2], delta[b][p//2]))
                               for p in range(4) for a, b in pairs
                               if delta[a][p//2] != delta[b][p//2]})
            assert expected == [tuple(edge) for edge in record['pre_final_pairs']]
            pre_final_checks += 1
            independent, _ = independent_endpoints(delta)
            assert independent == pairs
            endpoint_checks[size] += 1
            counts[size] += 1
    expected_counts = {r: independent_count(r, 2) for r in range(1, 6)}
    assert counts == expected_counts
    assert digest.hexdigest() == manifest['raw_sha256']
    report = dict(evidence='U restricted-growth counting recurrence; C full independent record and endpoint audit',
                  source=str(source), raw_sha256=digest.hexdigest(),
                  independent_DP_counts=expected_counts,
                  all_records_distinct_canonical_and_reachable=len(seen),
                  all_endpoint_witnesses_checked=witness_checks,
                  all_pre_final_pair_records_checked=pre_final_checks,
                  exact_independent_endpoint_crosschecks=dict(endpoint_checks),
                  scope='Completeness of the finite axis catalog, not a Rule30 realization or exclusion claim.')
    (HERE / 'canonical-axis-catalog-independent-audit.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    run()
