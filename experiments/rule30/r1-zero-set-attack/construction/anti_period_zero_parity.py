"""Bounded falsifier for the proposed next-zero parity lemma.

Start with column -1 identically0 and column0 anti-periodic over P.
Until another identically-zero column occurs, every next-column
monodromy is constant and its periodic trace is unique. Check whether
the first new zero column can be at odd distance. A counterexample
refutes the proposed uniform lemma; finite absence would not prove it.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def next_column(left,middle,T):
    assert middle
    image0,image1=0,1
    for t in range(T):
        a=(left>>t)&1;b=(middle>>t)&1
        image0=a^(b|image0);image1=a^(b|image1)
    assert image0==image1
    bit=image0;out=0
    for t in range(T):
        out|=bit<<t
        bit=((left>>t)&1)^(((middle>>t)&1)|bit)
    assert bit==image0
    return out


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--max-half-period',type=int,default=6)
    parser.add_argument('--cap',type=int,default=100000)
    args=parser.parse_args()
    results=[];counter=None
    for P in range(1,args.max_half_period+1):
        T=2*P;mask=(1<<P)-1
        for first in range(1<<P):
            X=first|((first^mask)<<P)
            left,middle=0,X;seen=set();columns=[0,X];outcome=None
            for distance in range(1,args.cap+1):
                if(left,middle) in seen:outcome=dict(kind='cycle_without_zero',distance=distance);break
                seen.add((left,middle))
                right=next_column(left,middle,T);columns.append(right)
                if right==0:
                    outcome=dict(kind='next_zero',distance=distance)
                    if distance%2:
                        counter=dict(P=P,T=T,first=first,X=X,distance=distance,columns=columns)
                    break
                left,middle=middle,right
            else:outcome=dict(kind='cap',distance=args.cap)
            results.append(dict(P=P,first=first,**outcome))
            if counter:break
        if counter:break
    output=HERE/f'anti-period-next-zero-maxP{args.max_half_period}.json';assert not output.exists()
    result=dict(evidence='C/M',counterexample=counter,results=results)
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__=='__main__':main()
