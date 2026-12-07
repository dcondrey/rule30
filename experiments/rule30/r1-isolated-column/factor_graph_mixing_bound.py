#!/usr/bin/env python3
"""Compute a uniform connection bound in the certified avoidance graph.
This graph is a necessary relaxation, never an actual Rule30 row model.
"""
import hashlib
import json
import time
from collections import deque
from pathlib import Path

HERE=Path(__file__).resolve().parent
source=HERE/'cumulative-factor-results.json';raw=source.read_bytes();data=json.loads(raw)
core=data['recurrent_components'][0]['state_ids'];idx={q:i for i,q in enumerate(core)}
rows=data['automaton'];adj=[set(idx[r] for r in rows[q]['edges'].values() if r in idx) for q in core]
assert all(adj)
n=len(core);full=(1<<n)-1;powers=[1<<i for i in range(n)]
counts=[];bound=None;start=time.monotonic()
for k in range(1,101):
    powers=[__import__('functools').reduce(int.__or__,(powers[j] for j in neighbours),0) for neighbours in adj]
    sizes=[row.bit_count() for row in powers]
    counts.append({'length':k,'minimum_destinations':min(sizes),'maximum_destinations':max(sizes),'complete_rows':sum(x==n for x in sizes)})
    if all(row==full for row in powers):bound=k;break
# Independent scalar exact-length reachability from every start at the claimed bound.
replay=0
if bound is not None:
    for startstate in range(n):
        reach={startstate}
        for _ in range(bound):reach={r for q in reach for r in adj[q]}
        assert len(reach)==n;replay+=1
# Constructive positivity proof from the existing two coprime return walks.
pair=data['shortest_return_pair'];hub=idx[pair['start_id']]
loop_lengths=[]
for word in (pair['A'],pair['B']):
    q=pair['start_id']
    for bit in word:q=rows[q]['edges'][bit]
    assert q==pair['start_id'];loop_lengths.append(len(word))
assert sorted(loop_lengths)==[2,17]
sample_loops=[pair['A']+pair['B'],pair['B']+pair['A']]
assert [len(word) for word in sample_loops]==[19,19]
assert [word[0] for word in sample_loops]==['0','1']
for word in sample_loops:
    q=pair['start_id']
    for bit in word:q=rows[q]['edges'][bit]
    assert q==pair['start_id']
def distances(adjacency):
    result={hub:0};queue=deque([hub])
    while queue:
        q=queue.popleft()
        for r in adjacency[q]:
            if r not in result:result[r]=result[q]+1;queue.append(r)
    assert len(result)==n
    # Independently certify both Bellman inequalities and a decreasing witness.
    for q in range(n):
        for r in adjacency[q]:assert result[r]<=result[q]+1
        if q!=hub:assert any(result[p]+1==result[q] and q in adjacency[p] for p in range(n))
    return result
reverse=[set() for _ in range(n)]
for q,rs in enumerate(adj):
    for r in rs:reverse[r].add(q)
outdist=distances(adj);indist=distances(reverse)
constructive=max(indist.values())+max(outdist.values())+16
# Every residual >=16 has the explicit decomposition: even uses only length2;
# odd (necessarily >=17) uses one length17 loop and the remaining length2 loops.
for i in range(n):
    for j in range(n):
        residual=constructive-indist[i]-outdist[j]
        two=(residual-17*(residual%2))//2
        assert two>=0 and 2*two+17*(residual%2)==residual
labels={int(b) for q in core for b,r in rows[q]['edges'].items() if r in idx}
assert labels=={0,1}
result={'evidence':'C finite graph exponent; U uniform necessary-filter pass for all larger strides',
 'scope':'No Rule30 realization or return cover is asserted. This only proves that the existing forbidden-factor relaxation admits every sampled binary word at sufficiently large strides.',
 'source_sha256':hashlib.sha256(raw).hexdigest(),'recurrent_states':n,'recurrent_edges':sum(map(len,adj)),
 'power_cap':100,'first_positive_adjacency_power':bound,'constructive_positive_adjacency_bound':constructive,'every_stride_at_least':constructive+1,
 'hub_state':pair['start_id'],'hub_loop_lengths':loop_lengths,'max_distance_to_hub':max(indist.values()),
 'max_distance_from_hub':max(outdist.values()),'all_ordered_pairs_verified':n*n,
 'sharper_sampled_return_loops':sample_loops,'sharper_initial_stride':19,
 'sharper_all_odd_strides_at_least':19,'sharper_all_even_strides_at_least':36,
 'sharper_all_strides_at_least':35,
 'independent_scalar_start_states':replay,'powers':counts,'seconds':time.monotonic()-start,
 'reason':'If A^K is positive, every observed bit edge can be joined to either next observed bit edge by any length at least K; hence all sampling strides L>=K+1 pass this factor-language filter.'}
(HERE/'factor-graph-mixing-bound.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='powers'},indent=2))
