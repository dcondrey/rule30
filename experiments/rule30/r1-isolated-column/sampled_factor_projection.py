#!/usr/bin/env python3
"""Exact necessary-language filter for a full binary return cover.

This projects the previously certified cumulative factor-avoidance graph;
it does not assert that its paths lift to Rule 30 right rows.
"""
import argparse
import hashlib
import json
import math
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stride',type=int,default=4)
    ap.add_argument('--max-subsets',type=int,default=10000)
    ap.add_argument('--seconds',type=float,default=20);args=ap.parse_args()
    assert args.stride>=1
    source=HERE/'cumulative-factor-results.json';raw=source.read_bytes();data=json.loads(raw)
    core=sorted({q for c in data['recurrent_components'] for q in c['state_ids']})
    index={q:i for i,q in enumerate(core)};rows=data['automaton']
    edges=[{int(b):index[r] for b,r in rows[q]['edges'].items() if r in index} for q in core]
    assert all(edges)
    def arbitrary(states):
        return {r for q in states for r in edges[q].values()}
    relation=[]
    for q,row in enumerate(edges):
        pair=[]
        for bit in range(2):
            dst={row[bit]} if bit in row else set()
            for _ in range(args.stride-1): dst=arbitrary(dst)
            pair.append(sum(1<<r for r in dst))
        relation.append(pair)
    def advance(state,bit):
        result=0
        while state:
            low=state&-state;state-=low;result|=relation[low.bit_length()-1][bit]
        return result
    initial=(1<<len(core))-1;parents={initial:None};queue=deque([initial])
    start=time.monotonic();transitions=0;missing=None;status=None
    while queue:
        if len(parents)>=args.max_subsets or time.monotonic()-start>=args.seconds:
            status='CAP';break
        state=queue.popleft()
        for bit in range(2):
            dst=advance(state,bit);transitions+=1
            if dst==0:
                chars=[str(bit)];cur=state
                while parents[cur] is not None:
                    cur,b=parents[cur];chars.append(str(b))
                missing=''.join(reversed(chars));status='MISSING_WORD';break
            if dst not in parents: parents[dst]=(state,bit);queue.append(dst)
        if missing is not None:break
    if status is None:status='FULL_SHIFT_PROJECTION'
    replay=[]
    if missing is not None:
        states=set(range(len(core)));replay.append(len(states))
        for bit in map(int,missing):
            states={edges[q][bit] for q in states if bit in edges[q]}
            for _ in range(args.stride-1):states=arbitrary(states)
            replay.append(len(states))
        assert not states
    # Strengthen a recurrent-language witness to a direct finite mask whenever
    # two copies already extinguish the entire (including transient) graph.
    full_replay=None
    if missing is not None:
        full_edges=[{int(b):r for b,r in row['edges'].items()} for row in rows]
        word=missing*2;states=set(range(len(rows)));counts=[len(states)]
        for position,bit in enumerate(map(int,word)):
            if position:
                for _ in range(args.stride-1):
                    states={r for q in states for r in full_edges[q].values()}
            states={full_edges[q][bit] for q in states if bit in full_edges[q]}
            counts.append(len(states))
        full_replay={'sampled_word':word,'state_counts':counts,
                     'empty_without_trailing_unsampled_cells':not states}
    maskfile=HERE.parent/'terminal-period'/'core-factor-results.json'
    masks=json.loads(maskfile.read_text())['masks'];direct=[]
    for mask in masks:
        fixed=[i for i,b in enumerate(mask) if b!='?']
        gcd=math.gcd(*(i-fixed[0] for i in fixed[1:]))
        if gcd%args.stride==0:
            direct.append({'mask':mask,'offset_gcd':gcd,'sampled_mask':mask[fixed[0]::args.stride]})
    result={'evidence':'C exact finite graph projection; U necessary filter from certified factors',
            'scope':'A missing word excludes arbitrary return observations at this stride. A full projection only clears the known-factor filter and does not prove realization.',
            'source_sha256':hashlib.sha256(raw).hexdigest(),'stride':args.stride,
            'required_burn_in':data['max_required_burn_in_rho_samples'],
            'recurrent_states':len(core),'sampled_subsets':len(parents),'sampled_transitions':transitions,
            'status':status,'shortest_missing_word':missing,'independent_set_replay_counts':replay,
            'full_graph_double_word_replay':full_replay,
            'direct_sparse_masks':direct,'seconds':time.monotonic()-start,
            'max_subsets':args.max_subsets,'seconds_cap':args.seconds}
    output=HERE/f'sampled-factor-projection-L{args.stride}.json';output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__': main()
