"""Exact depth-five diagnostic of the retained 50-candidate depth-four pool."""
from collections import Counter
import gzip
import hashlib
import json

from direct_dfa_offaxis_encoding import HERE
from direct_dfa_prefix_gates import check_prefix_depth
from diagnose_offaxis_pool import common_depth, actual_failure


def main():
    source = HERE/'direct-dfa-offaxis-R30-N4-R3-T40-q8-depth4-cadical300.json.gz'
    compressed = source.read_bytes()
    raw = gzip.decompress(compressed)
    provenance = json.loads(source.with_name(source.name+'.provenance.json').read_text())
    assert hashlib.sha256(raw).hexdigest() == provenance['raw_sha256']
    assert hashlib.sha256(compressed).hexdigest() == provenance['gzip_sha256']
    assert len(raw) == provenance['raw_bytes'] and len(compressed) == provenance['gzip_bytes']
    data = json.loads(raw)
    assert data['candidate_count'] == 50 and data['path_cut_count'] == 712
    assert data['prefix_depth'] == 4 and data['necessary_OR_tail_prune']
    minimum = [None]*50
    depths = Counter()
    for cut in data['counterexamples']:
        depth = common_depth(cut['time'], cut['space'])
        assert depth >= 5
        depths[depth] += 1
        i = cut['candidate']
        minimum[i] = depth if minimum[i] is None else min(depth, minimum[i])
    checks = []
    for i, candidate in enumerate(data['candidate_models']):
        checked = check_prefix_depth(candidate['model'], 5, 30)
        if not checked['valid']:
            assert common_depth(checked['time'], checked['space']) == 5
            assert actual_failure(candidate['model'], checked['time'], checked['space']) == checked['values']
        checks.append(dict(candidate=i, minimum_saved_failure_depth=minimum[i], **checked))
    result = dict(evidence='M', source=str(source), source_raw_sha256=provenance['raw_sha256'],
                  source_gzip_sha256=provenance['gzip_sha256'], candidates=50, path_cuts=712,
                  saved_failure_suffix_depth_histogram=dict(depths),
                  candidate_minimum_failure_depth_histogram=dict(Counter(minimum)),
                  complete_depth5_passes=sum(row['valid'] for row in checks),
                  complete_depth5_failures=sum(not row['valid'] for row in checks),
                  depth5_checks=checks,
                  scope='Finite saved-pool diagnostic only; no new synthesis or class exclusion.')
    destination = HERE/'direct-dfa-offaxis-N4-R3-depth4-pool-diagnostic.json'
    if destination.exists():
        assert json.loads(destination.read_text()) == json.loads(json.dumps(result))
    else:
        destination.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'depth5_checks'}, indent=2))


if __name__ == '__main__':
    main()
