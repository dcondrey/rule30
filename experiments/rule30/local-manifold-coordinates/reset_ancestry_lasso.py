"""Finite inverse-transducer certificate for every retained reset-family word."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
PREFIX='1000011000'+'10101000101'  # right edge through the nonperiodic left prefix
BLOCK='1110011'


def step(state, bit):
    result=[]
    for pair in state:
        b,c=pair>>1,pair&1
        bit ^= b|c
        result.append(2*bit+b)
    return tuple(result)


def feed(state, word):
    for bit in word:
        state=step(state,int(bit))
    return state


def run():
    state=feed((0,0,0),PREFIX)
    states=[]
    seen={}
    while state not in seen:
        seen[state]=len(states)
        states.append(state)
        state=feed(state,BLOCK)
    start=seen[state]
    period=len(states)-start
    out=dict(prefix=PREFIX,block=BLOCK,word='prefix + block^(k+2), k>=0',
             inverse_layers=3,states=states,cycle_start=start,cycle_length=period,
             depth_by_state=[next((j for j,v in enumerate(s) if v),3) for s in states],
             code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             scope='Finite inverse-transducer orbit under an exact repeated block; quantifier over all k comes from the cycle.')
    BASE.joinpath('reset_ancestry_lasso.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    run()
