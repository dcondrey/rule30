"""Exact candidate diagnostics for the saved N4 prefix-depth3 pool.

No new diagrams are searched.  A depth-four failure is either witnessed
by an already saved ordinary gate inside one depth-four suffix block, or
found by checking the complete finite depth-four prefix criterion.
"""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import time

from direct_dfa_odd_or_tail_prune import tail_composed_sites
from direct_dfa_odd_phase_observation import classify
from direct_dfa_prefix_gates import check_prefix_depth
from verify_direct_dfa_path import scalar
from streamed_report import load_streamed
from memory2_pair_extension import FWD

HERE = Path(__file__).resolve().parent


def common_depth(t, x):
    assert t >= 0 and x >= 1
    return max((t ^ (t+1)).bit_length(), ((x-1) ^ (x+1)).bit_length())


def actual_failure(model, t, x):
    values = [scalar(model, *point) for point in ((t,x-1),(t,x),(t,x+1),(t+1,x))]
    assert values[3] != FWD[30](*values[:3])
    return values


def main():
    source = HERE/'direct-dfa-offaxis-R30-N4-R3-T40-q8-depth3-cadical300.json.gz'
    data = load_streamed(source)
    provenance = json.loads(source.with_name(source.name+'.provenance.json').read_text())
    assert data.raw_sha256 == provenance['raw_sha256'] and data.raw_bytes == provenance['raw_bytes']
    assert hashlib.sha256(source.read_bytes()).hexdigest() == provenance['gzip_sha256']
    assert (data['states'],data['maximum_axis_states'],data['period'],data['spatial']) == (4,3,40,8)
    catalog = json.loads((HERE/'direct-dfa-odd-phase-N3-T40-q8.json').read_text())['records']
    sites = {tuple(map(tuple, r['axis'])):tail_composed_sites(r) for r in catalog}
    flags, tail_examples = [], {}
    axis_sizes = defaultdict(Counter)
    counts = Counter()
    last = time.monotonic()
    for index, candidate in enumerate(data['candidate_models']):
        model = candidate['model']
        observed = classify(model)
        assert json.loads(json.dumps(observed)) == candidate['observation']
        assert observed['R1_countermodel_observation']
        order = observed['axis_order']
        assert order == list(range(len(order))) and len(order) <= 3
        axis = tuple((model['transitions'][q][0],model['transitions'][q][2]) for q in order)
        values = [(p,q,model['outputs'][p][0][model['transitions'][q][2*(p % 2)]]) for p,q in sites[axis]]
        zero = not any(value for _,_,value in values)
        kind = 'eventually_zero' if zero else 'nonzero_eventual_period'
        counts[kind] += 1
        axis_sizes[len(order)][kind] += 1
        flags.append(kind)
        if kind not in tail_examples:
            tail_examples[kind] = dict(candidate=index,axis=[list(row) for row in axis],
                                       composed_tail_values=values)
        if time.monotonic()-last > 10:
            print(json.dumps(dict(progress='exact centre-tail classification', candidates=index+1)),flush=True)
            last=time.monotonic()
    assert len(flags) == data['candidate_count']
    minimum = [None]*len(flags)
    witness = [None]*len(flags)
    failure_depths = Counter()
    failure_depths_by_tail = defaultdict(Counter)
    for index, cut in enumerate(data['counterexamples']):
        assert cut['kind']=='gate'
        t,x=cut['time'],cut['space']
        depth=common_depth(t,x)
        # Any failure inside a depth-three block would contradict the
        # already satisfied uniform depth-three condition.
        assert depth>=4
        failure_depths[depth]+=1
        failure_depths_by_tail[flags[cut['candidate']]][depth]+=1
        candidate=cut['candidate']
        if minimum[candidate] is None or depth<minimum[candidate]:
            minimum[candidate]=depth
            witness[candidate]=dict(source_cut=index,time=t,space=x,
                                    values=[p['output_value'] for p in cut['paths']])
    assert sum(failure_depths.values())==data['path_cut_count']
    candidate_depths=Counter(minimum)
    assert None not in candidate_depths
    depth4_counts=defaultdict(Counter)
    depth4_passed=[]
    depth4_failed_examples={}
    complete_depth4_checks=0
    saved_depth4_witnesses=0
    for index,candidate in enumerate(data['candidate_models']):
        model=candidate['model']
        if minimum[index]==4:
            failure=witness[index]
            assert actual_failure(model,failure['time'],failure['space'])==failure['values']
            assert common_depth(failure['time'],failure['space'])==4
            result=dict(valid=False,**failure)
            saved_depth4_witnesses+=1
        else:
            result=check_prefix_depth(model,4,30)
            complete_depth4_checks+=1
            if not result['valid']:
                assert common_depth(result['time'],result['space'])<=4
                assert actual_failure(model,result['time'],result['space'])==result['values']
        kind=flags[index]
        outcome='passes_depth4' if result['valid'] else 'fails_depth4'
        depth4_counts[kind][outcome]+=1
        if result['valid']:
            depth4_passed.append(dict(candidate=index,tail=kind,checked_gates=result['gates'],
                                      smallest_saved_failure_depth=minimum[index]))
        elif kind not in depth4_failed_examples:
            depth4_failed_examples[kind]=dict(candidate=index,**result)
        if time.monotonic()-last>10:
            print(json.dumps(dict(progress='depth-four candidate diagnostic',candidates=index+1,
                                  passed=len(depth4_passed))),flush=True)
            last=time.monotonic()
    result=dict(evidence='M exact diagnostics of one finite candidate pool; no realization inference',
                source_raw_sha256=data.raw_sha256,source_gzip_sha256=provenance['gzip_sha256'],
                candidates=len(flags),gate_failures=data['path_cut_count'],
                exact_eventual_centre_counts=dict(counts),by_axis_size=dict(axis_sizes),
                eventual_zero_fraction=f"{counts['eventually_zero']}/{len(flags)}",
                failure_common_suffix_depth_histogram=dict(failure_depths),
                candidate_minimum_failure_suffix_depth_histogram=dict(candidate_depths),
                failure_depth_histograms_by_tail=dict(failure_depths_by_tail),
                depth4_by_tail=dict(depth4_counts),depth4_pass_fraction=f'{len(depth4_passed)}/{len(flags)}',
                existing_depth4_witnesses_checked=saved_depth4_witnesses,
                complete_depth4_criteria_checked=complete_depth4_checks,
                depth4_passed_candidates=depth4_passed,tail_examples=tail_examples,
                depth4_failure_examples=depth4_failed_examples,
                scope='Selects the next necessary encoding condition; does not prove any model realizable or exclude an automatic class.')
    destination=HERE/'direct-dfa-offaxis-N4-R3-depth3-pool-diagnostic.json'
    normalized=json.loads(json.dumps(result))
    if destination.exists():
        assert json.loads(destination.read_text())==normalized
    else:
        destination.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in
                      ('tail_examples','depth4_failure_examples','depth4_passed_candidates')},indent=2))
    data.close()


if __name__=='__main__':
    main()
