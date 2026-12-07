"""Finite validation of the periodic-enclosure obstruction; no P1 proof."""
from __future__ import annotations
import hashlib
import itertools
import json
import sys
from pathlib import Path

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path[:0]=[str(HERE.parent/'ladder'),str(HERE.parent/'ladder-rung2')]
from ladder import FWD, INV
from controls import rule90_control


def scalar(rule,l,c,r):
    return (rule>>((l<<2)|(c<<1)|r))&1


def h(word,rule):
    return tuple(scalar(rule,*word[i:i+3]) for i in range(len(word)-2))


def channel():
    result={}
    for rule in (30,90):
        rows=[]
        for a,b,c in itertools.product((0,1),repeat=3):
            word=(0,a,0,b,0,c)
            actual=h(h(word,rule),rule)
            expected=((1-a)*b,a^((1-b)*c)) if rule==30 else (0,a^c)
            assert actual==expected
            rows.append(dict(z=f'{a}{b}{c}',two_step_pair=list(actual)))
        result[str(rule)]=dict(assignments=8,mismatches=0,rows=rows)
    witness=(0,0,0,1,0)
    first=h(witness,30); second=h(first,30)
    assert first==(0,1,1) and second==(1,)
    result['smallest_rising_pair_witness']=[''.join(map(str,x)) for x in (witness,first,second)]
    return result


def wave_graph():
    edges=[]
    graph={i:set() for i in range(16)}
    for word in itertools.product((0,1),repeat=5):
        if h(h(word,30),30)[0]!=word[0]: continue
        a=int(''.join(map(str,word[:4])),2)
        b=int(''.join(map(str,word[1:])),2)
        graph[a].add(b)
        edges.append(''.join(map(str,word)))
    # Independent transitive closure is sufficient on this 16-vertex graph.
    reach={i:set(v) for i,v in graph.items()}
    for k in range(16):
        for i in range(16):
            if k in reach[i]: reach[i]|=reach[k]
    recurrent=[i for i in range(16) if i in reach[i]]
    assert recurrent==[0,5,10] and len(edges)==20
    return dict(local_words_checked=32,admissible_edges=20,edges=edges,
                recurrent_vertices=[f'{i:04b}' for i in recurrent],
                cycles=[['0000'],['0101','1010']])


def strip_step(state,m,left,right,rule):
    bits=[left]+[(state>>j)&1 for j in range(m)]+[right]
    return sum(scalar(rule,*bits[j:j+3])<<j for j in range(m))


def periodic_strips():
    results=[]
    for rule in (30,90):
        seeds=maps=transitions=0
        max_multiplier=0
        for m in range(6):
            for period in range(1,4):
                for left in range(1<<period):
                    for right in range(1<<period):
                        maps+=1
                        mapping=[]
                        for seed in range(1<<m):
                            row=seed
                            for phase in range(period):
                                row=strip_step(row,m,(left>>phase)&1,(right>>phase)&1,rule)
                                transitions+=1
                            mapping.append(row)
                        for seed in range(1<<m):
                            seeds+=1
                            visited={}; row=seed
                            while row not in visited:
                                visited[row]=len(visited)
                                row=mapping[row]
                            mu=visited[row]; d=len(visited)-mu
                            assert mu+d<=1<<m
                            max_multiplier=max(max_multiplier,d)
        assert seeds==5292 and maps==504
        results.append(dict(rule=rule,interior_widths=[0,5],boundary_periods=[1,3],
                            maps=maps,seeds=seeds,one_step_evaluations=transitions,
                            largest_cycle_multiplier=max_multiplier,bound_violations=0))
    return results


def torus_and_fronts():
    rows=['0000001','1000011','0100110','1111101']
    for t,row in enumerate(rows):
        for j in range(7):
            assert scalar(30,int(row[(j-1)%7]),int(row[j]),int(row[(j+1)%7]))==int(rows[(t+1)%4][j])
    c=''.join(row[0] for row in rows)
    r=''.join(row[1] for row in rows)
    l=''.join(row[-1] for row in rows)
    assert (c,r,l)==('0101','0011','1101')
    # Pin/pass identity and its rule-specific counterpart, all local inputs.
    for rule in (30,90):
        for a,b,d in itertools.product((0,1),repeat=3):
            nxt=scalar(rule,a,b,d)
            assert nxt==FWD[rule](a,b,d) and INV[rule](nxt,b,d)==a
    return dict(rows=rows,local_updates=28,c=c,r=r,l=l,rho=r[::2],
                status='counterexample to same-period inheritance only')


def rule90_lone_seed():
    horizon=4096
    offset=horizon+2
    row=1<<offset
    cols={j:[] for j in range(-16,17)}
    for t in range(horizon+1):
        for j in cols: cols[j].append((row>>(offset+j))&1)
        row=(row<<1)^(row>>1)
    assert cols[0]==[1]+[0]*horizon
    ones=[t for t,b in enumerate(cols[1]) if b]
    expected=[(1<<j)-1 for j in range(1,13)]
    assert ones==expected
    checks=0
    windows=[]
    for j in cols:
        if j==0: continue
        a=abs(j)
        for n in range(1,13):
            if (1<<(n-1))<a: continue
            spike=(1<<n)-a
            assert cols[j][spike]==1
            start=1<<n
            end=min((1<<(n+1))-a-1,horizon)
            if start<=end:
                assert not any(cols[j][start:end+1])
                checks+=1
            windows.append(dict(column=j,n=n,one_at=spike,zero_start=start,zero_end=end))
    return dict(horizon=horizon,columns=[-16,16],center='1 then all zero',
                column1_one_times=ones,noncentral_zero_blocks_checked=checks,
                claim='finite regression of symbolic all-n identities',windows=windows)


def main():
    frozen=[HERE.parent/'ladder/ladder.py',HERE.parent/'ladder-rung2/controls.py',
            HERE.parent/'p1-period2-invariant/right_trace_forbidden.py']
    hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in frozen}
    assert hashes['experiments/rule30/ladder/ladder.py']=='589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
    controls=rule90_control(6)
    assert all(x['L90_bijective'] and x['torus_ok'] for x in controls)
    out=dict(evidence='C: bounded verification of explicitly stated symbolic lemmas',
             channel=channel(),wave_graph=wave_graph(),periodic_strips=periodic_strips(),
             torus=torus_and_fronts(),rule90=rule90_lone_seed(),
             unchanged_rule90_control=controls,frozen_sha256=hashes)
    (HERE/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('rule90','channel')},indent=2))
    print(json.dumps(dict(rule90_horizon=4096,channel_assignments_per_rule=8,
                         rule90_blocks=out['rule90']['noncentral_zero_blocks_checked'])))

if __name__=='__main__': main()
