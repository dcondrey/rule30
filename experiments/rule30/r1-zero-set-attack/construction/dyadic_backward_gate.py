"""Exact backward necessary-set iteration near a dyadic source pulse.

For fixed backward distance d from fine pulse 2^(n+1)-1, the coarse
source time is 2^n-D with D=floor(d/2)+1.  On every fixed spatial window
and for n large enough its row is periodic with period
2^(ceil(log2(D))+1).  The scale2 factor output is therefore periodic
with period lcm(q,2^(ceil(log2(D))+2)), independently of factor radius.

Each backward step enumerates ALL periodic preimages of that period,
retaining the required centre clock. Extinction proves the candidate
background impossible at every radius; nonextinction is inconclusive.
"""
from __future__ import annotations
import json
from math import lcm
from pathlib import Path
from dyadic_preimage_gate import periodic_preimages,step

HERE=Path(__file__).resolve().parent


def repeat(row,width,wanted_width):
    assert wanted_width%width==0
    return sum(row<<(j*width) for j in range(wanted_width//width))


def main():
    q=14
    records=[]
    for b3 in range(1<<q):
        b0=step(b3,q);b1=step(b0,q);b2=step(b1,q)
        if step(b2,q)!=b3 or b3&1:continue
        clock=[b&1 for b in(b0,b1,b2,b3)]
        frontier={b0};width=q;counts=[]
        for d in range(32):
            D=d//2+1
            a=(D-1).bit_length()
            new_width=lcm(q,1<<(a+2))
            new=set()
            for target in frontier:
                for source in periodic_preimages(repeat(target,width,new_width),new_width):
                    if(source&1)!=clock[(3-d)%4]:continue
                    if d==0 and ((source>>1)&1)==((b3>>1)&1):continue
                    new.add(source)
            frontier=new;width=new_width
            counts.append(dict(backward_distance=d,spatial_period_bound=width,reachable_rows=len(frontier)))
            if not frontier:break
            if len(frontier)>100000:raise RuntimeError('Frontier cap; no extinction conclusion.')
        records.append(dict(background_phases=[b0,b1,b2,b3],clock=''.join(map(str,clock)),counts=counts,
                            extinct=not frontier,surviving_rows=sorted(frontier)))
    result=dict(evidence='C',q=q,T=4,scale=2,backgrounds=len(records),all_extinct=all(r['extinct'] for r in records),records=records)
    output=HERE/'dyadic-backward-gate-T4-q14-scale2.json'
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}),flush=True)
    for r in records:
        if len(r['counts'])>1:print(json.dumps(r),flush=True)


if __name__=='__main__':main()
