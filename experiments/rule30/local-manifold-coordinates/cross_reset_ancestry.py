"""Finite ancestry of five saved reset rows, without rerunning their traces."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent
SOURCE=BASE.parent/'p1-period2-invariant/paired_front_return.json'


def inverse(word):
    # Physical coordinates of the output are 0,...,width-1.
    # A finite parent can occupy only 1,...,width-2.
    width=word.bit_length()
    if width<3:
        return None
    parent={}
    for i in range(width-1,0,-1):
        parent[i-1]=((word>>i)&1) ^ (parent.get(i,0)|parent.get(i+1,0))
    if parent[0] or not parent.get(1) or not parent.get(width-2):
        return None
    for i in range(width):
        output=(30>>(4*parent.get(i-1,0)+2*parent.get(i,0)+parent.get(i+1,0)))&1
        if output!=((word>>i)&1):
            return None
    return sum(parent.get(i,0)<<(i-1) for i in range(1,width-1))


def run():
    saved=json.loads(SOURCE.read_text())
    results=[]
    for row in saved['family_controls']:
        initial=int(row['seed_packed_origin_minus_depth'])
        chain=[initial]
        while True:
            parent=inverse(chain[-1])
            if parent is None:
                break
            chain.append(parent)
        results.append(dict(M=row['depth'],finite_ancestry_depth=len(chain)-1,
                            initial_width=initial.bit_length(),
                            ancestral_core_width=chain[-1].bit_length(),
                            chain_hex=[hex(w) for w in chain],
                            core_left_prefix=''.join(str((chain[-1]>>i)&1)
                                                 for i in range(min(20,chain[-1].bit_length())))))
    out=dict(source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
             code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             results=results,scope='Only finite predecessor chains of the five saved reset rows; no new forward trajectory or census.')
    BASE.joinpath('cross_reset_ancestry.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    run()
