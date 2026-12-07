"""Exact recurrent-prefix test for a specified finite K5-ether perturbation.

K(a)_i=a_(i-2) XOR (a_(i-1) OR a_i). Negative sites are the phase0
ether, whose externally known K clock has period5. A row is specified
by XORing a finite integer defect mask into the repeated block7.

At each new coordinate, its monodromy is constant, identity, or flip.
A constant image unequal to the specified initial bit proves that
prefix is not recurrent. Otherwise the exact cycle is extended, with
period unchanged or doubled. Finite survival is not infinite recurrence.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ETHER=(7,19,123,18,126)


def inputs(row,coordinate,time):
    return tuple((row>>j)&1 if j>=0 else(ETHER[time%5]>>(j%8))&1 for j in(coordinate-2,coordinate-1))


def extend(parent,coordinate,wanted,max_period):
    a0,a1=0,1
    for t,row in enumerate(parent):
        left,mid=inputs(row,coordinate,t)
        a0=left^(mid|a0);a1=left^(mid|a1)
    if a0==a1:
        kind='constant'
        if wanted!=a0:
            return None,dict(kind=kind,monodromy=[a0,a1],prescribed_initial_bit=wanted,
                driver_left=''.join(str(inputs(row,coordinate,t)[0]) for t,row in enumerate(parent)),
                driver_middle=''.join(str(inputs(row,coordinate,t)[1]) for t,row in enumerate(parent)))
        repeats=1
    elif a0==0:kind='identity';repeats=1
    else:kind='negation';repeats=2
    period=len(parent)*repeats
    if period>max_period:return None,dict(kind='period_cap',monodromy_kind=kind,required_period=period)
    bit=wanted;result=[]
    for _ in range(repeats):
        for t,row in enumerate(parent):
            result.append(row|(bit<<coordinate))
            left,mid=inputs(row,coordinate,t);bit=left^(mid|bit)
    assert bit==wanted
    return result,dict(kind=kind,monodromy=[a0,a1],prescribed_initial_bit=wanted)


def check(defect_mask,max_width=256,max_period=40960):
    assert defect_mask>0 and defect_mask&1
    parent=[0]*5;records=[]
    for i in range(max_width):
        wanted=((7>>(i%8))^(defect_mask>>i))&1
        child,info=extend(parent,i,wanted,max_period)
        record=dict(coordinate=i,parent_period=len(parent),**info)
        if child is None:
            return dict(defect_mask=defect_mask,first_defect=0,defect_width=defect_mask.bit_length(),
                outcome='nonrecurrent' if info['kind']=='constant' else'cap',
                completed_width=i,records=records,failure=record)
        parent=child;record['period']=len(parent);records.append(record)
    return dict(defect_mask=defect_mask,first_defect=0,defect_width=defect_mask.bit_length(),outcome='finite_survival',
        completed_width=max_width,period=len(parent),records=records)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--defect-mask',type=lambda s:int(s,0),default=1)
    parser.add_argument('--max-width',type=int,default=256)
    parser.add_argument('--max-period',type=int,default=40960)
    args=parser.parse_args()
    result=check(args.defect_mask,args.max_width,args.max_period)
    result.update(evidence='C/M: exact finite prefix outcome; survival is not infinite recurrence',ether=list(ETHER))
    output=HERE/f'ether-recurrence-mask{args.defect_mask}-width{args.max_width}.json'
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
