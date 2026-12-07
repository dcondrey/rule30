"""Bounded exact falsifier of alternating genuine-doubling parity.

Start at a doubled anti-P column and traverse all recurrent right-column
extensions of its period2P, including both branches at identity gates.
The next negation gate doubles again. Test its coordinate parity.
Finite absence of a counterexample is not a uniform proof.
"""
from __future__ import annotations
import argparse
from collections import deque
import json
from pathlib import Path
from anti_period_zero_parity import next_column

HERE=Path(__file__).resolve().parent


def run(P,first,cap):
    T=2*P;mask=(1<<P)-1;X=first|((first^mask)<<P)
    start=(0,X,0);seen={start:None};queue=deque([(start,0)])
    doubles=[]
    while queue:
        state,coordinate=queue.popleft();left,middle,parity=state
        if middle:
            choices=[next_column(left,middle,T)]
        elif left.bit_count()%2:
            target_coordinate=coordinate+1
            doubles.append(target_coordinate%2)
            if target_coordinate%2==0:
                path=[];current=state
                while current is not None:
                    path.append(current);current=seen[current]
                path.reverse()
                return dict(outcome='counterexample',P=P,first=first,T=T,X=X,second_doubling_coordinate=target_coordinate,
                    reached_states=len(seen),column_pair_path=path)
            continue
        else:
            zero=0;bit=0
            for t in range(T):
                zero|=bit<<t;bit^=(left>>t)&1
            assert bit==0
            choices=[zero,zero^((1<<T)-1)]
        for right in choices:
            successor=(middle,right,1-parity)
            if successor not in seen:
                if len(seen)>=cap:return dict(outcome='cap',P=P,first=first,reached_states=len(seen))
                seen[successor]=state;queue.append((successor,coordinate+1))
    return dict(outcome='complete_no_counterexample',P=P,first=first,reached_states=len(seen),next_doubling_parities=sorted(set(doubles)))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--periods',type=int,nargs='+',default=[1,2,3,5])
    parser.add_argument('--cap',type=int,default=100000)
    args=parser.parse_args();results=[]
    for P in args.periods:
        for first in range(1<<P):
            result=run(P,first,args.cap);results.append(result)
            if result['outcome']=='counterexample':break
        if results[-1]['outcome']=='counterexample':break
    output=HERE/('doubling-parity-P'+'-'.join(map(str,args.periods))+'.json');assert not output.exists()
    output.write_text(json.dumps(dict(evidence='C/M',results=results),indent=2)+'\n')
    print(json.dumps([{k:v for k,v in result.items() if k!='column_pair_path'} for result in results]),flush=True)


if __name__=='__main__':main()
