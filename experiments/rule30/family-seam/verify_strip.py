"""Independent scalar truth-table transition arrays for the strip certificate."""
from __future__ import annotations
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent


def tables(width,rule):
    states=np.arange(1<<width,dtype=np.uint32)
    result=[]
    for phase in (0,1):
        exterior=[]
        for e in (0,1):
            out=np.zeros(len(states),dtype=np.uint32)
            for j in range(width):
                left=phase if j==0 else ((states>>(j-1))&1)
                center=(states>>j)&1
                right=e if j==width-1 else ((states>>(j+1))&1)
                index=(left<<2)|(center<<1)|right
                out|=((rule>>index)&1)<<j
            exterior.append(out)
        result.append(exterior)
    return result


def image(rows,word,transitions):
    for bit in word:
        for phase in (0,1):
            rows=np.unique(np.concatenate([table[rows] for table in transitions[phase]]))
        rows=rows[(rows&1)==int(bit)]
    return rows


def fixed(width,word,transitions):
    rows=np.arange(1,1<<width,2,dtype=np.uint32)
    counts=[len(rows)]
    while True:
        following=image(rows,word,transitions)
        assert np.all(np.isin(following,rows,assume_unique=True))
        counts.append(len(following))
        if np.array_equal(rows,following): return rows,counts
        rows=following


def main():
    width=20
    transitions=tables(width,30)
    rows,counts=fixed(width,'001',transitions)
    saved=json.loads((HERE/'strip-w20-r30.json').read_text())
    assert counts==saved['gap2_counts']
    assert list(map(int,rows))==list(map(int,(HERE/saved['sinf_file']).read_text().split()))
    excursion=image(rows,'0000100001',transitions)
    after=[len(excursion)]
    for _ in range(7):
        excursion=image(excursion,'001',transitions)
        after.append(len(excursion))
    assert after==saved['excursion_then_gap2_counts']
    assert after[6]==0
    pure4,pure4_counts=fixed(width,'00001',transitions)
    assert len(rows)>0 and len(pure4)>0
    r90=tables(8,90)
    r90_rows,r90_counts=fixed(8,'001',r90)
    r90_end=image(r90_rows,'0000100001'+'001'*6,r90)
    assert len(r90_rows)==len(r90_end)==128
    out=dict(independent_truth_table=True,width=width,
             individual_transitions=4*(1<<width),gap2_counts=counts,
             excursion_then_gap2_counts=after,pure_gap4_counts=pure4_counts,
             rule90_width8_gap2_counts=r90_counts,rule90_excursion_then_6_blocks=len(r90_end),
             sinf_sha256=hashlib.sha256((HERE/saved['sinf_file']).read_bytes()).hexdigest())
    (HERE/'strip-verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out),flush=True)

if __name__=='__main__': main()
