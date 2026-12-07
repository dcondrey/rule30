"""Complete finite recurrent-prefix cycles over the period5 left ether.

The first defect is at site0, where phase0 etherbit1 is flippedto0.
Only vertices at timephase0 mod5 are possible initial rows. Report the
smallest initial defect width among them, without asymptotic inference.
"""
from __future__ import annotations
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from ether_recurrence_prefix import inputs

HERE=Path(__file__).resolve().parent


def monodromy(cycle,i):
    zero,one=0,1
    for t,row in enumerate(cycle):
        a,b=inputs(row,i,t);zero=a^(b|zero);one=a^(b|one)
    return(zero,one)


def child(cycle,i,initial,repetitions):
    bit=initial;out=[]
    for _ in range(repetitions):
        for t,row in enumerate(cycle):
            out.append(row|(bit<<i));a,b=inputs(row,i,t);bit=a^(b|bit)
    assert bit==initial
    return out


def statistics(cycles,width):
    background=sum(((7>>(j%8))&1)<<j for j in range(width))
    best=None;min_width=width+1;min_weight=width+1
    count=0
    for ci,cycle in enumerate(cycles):
        for phase in range(0,len(cycle),5):
            row=cycle[phase];defect=row^background
            assert defect&1
            count+=1
            if defect.bit_length()<min_width:
                min_width=defect.bit_length();best=dict(row=row,defect_mask=defect,cycle=ci,phase=phase,period=len(cycle))
            min_weight=min(min_weight,defect.bit_count())
    return dict(width=width,cycles=len(cycles),all_cycle_vertices=sum(map(len,cycles)),phase0_vertices=count,
        period_histogram=dict(Counter(map(len,cycles))),minimum_defect_width=min_width,minimum_defect_weight=min_weight,witness=best)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--max-width',type=int,default=128)
    parser.add_argument('--vertex-cap',type=int,default=100000)
    args=parser.parse_args()
    cycles=[child([0]*5,0,0,1)]
    records=[statistics(cycles,1)]
    for i in range(1,args.max_width):
        plans=[];vertices=0;counts=Counter()
        for cycle in cycles:
            a,b=monodromy(cycle,i)
            if a==b:plan=[(a,1)];kind='constant'
            elif a==0:plan=[(0,1),(1,1)];kind='identity'
            else:plan=[(0,2)];kind='negation'
            plans.append(plan);vertices+=sum(len(cycle)*r for _,r in plan);counts[kind]+=1
        if vertices>args.vertex_cap:
            stopped=dict(kind='vertex_cap',attempted_width=i+1,planned_vertices=vertices);break
        cycles=[child(cycle,i,b,r) for cycle,plan in zip(cycles,plans) for b,r in plan]
        record=statistics(cycles,i+1);record['monodromy_counts']=dict(counts);records.append(record)
        if i<16 or i%8==7:print(json.dumps(record),flush=True)
    else:stopped=dict(kind='maximum_width')
    result=dict(evidence='C/M: exact finite widths, not a proof of unbounded defect width',background=[7,19,123,18,126],first_defect=0,completed_width=records[-1]['width'],stopped=stopped,records=records)
    output=HERE/f'ether-recurrent-cycles-width{args.max_width}-cap{args.vertex_cap}.json';assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    with gzip.open(HERE/f'ether-recurrent-cycles-width{args.max_width}-cap{args.vertex_cap}-final.json.gz','wt') as f:
        json.dump(dict(width=records[-1]['width'],cycles=cycles),f)
    print(json.dumps({k:v for k,v in result.items() if k!='records'}),flush=True)


if __name__=='__main__':main()
