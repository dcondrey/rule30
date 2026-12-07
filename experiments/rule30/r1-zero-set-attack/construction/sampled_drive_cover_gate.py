"""Exact finite-cone gates for full binary observation-cover proposals.

No census is used as a proof of R1. A missing sampled word is itself a
uniform obstruction to the stated full-shift covering construction.
"""
import itertools
import json
from pathlib import Path
import numpy as np
from memory2_pair_extension import FWD

HERE=Path(__file__).resolve().parent


def trace(row,drive,n,rule):
    cells=list(map(int,row));observed=[]
    horizon=(n-1)*len(drive)+1
    assert len(cells)>=horizon
    for t in range(horizon):
        if t%len(drive)==0:observed.append(str(cells[0]))
        boundary=int(drive[t%len(drive)])
        cells=[FWD[rule](boundary if j==0 else cells[j-1],cells[j],cells[j+1])
               for j in range(len(cells)-1)]
    return ''.join(observed)


def language(drive,n,rule):
    width=(n-1)*len(drive)+1
    assert width<=21 and drive[0]=='0'
    cells=np.arange(1<<width,dtype=np.uint32)
    labels=np.zeros_like(cells)
    history=[];first=None
    for t in range(width):
        if t%len(drive)==0:
            i=t//len(drive);labels|=(cells&1)<<i
            words,rows=np.unique(labels,return_index=True)
            count=len(words);history.append(dict(samples=i+1,words=count,full=1<<(i+1)))
            if first is None and count<1<<(i+1):
                present=set(map(int,words));missing=[]
                for value in range(1<<(i+1)):
                    if value not in present:missing.append(''.join(str(value>>j&1) for j in range(i+1)))
                missing.sort();word=missing[0];prefix=word[:-1]
                prefixval=sum(int(b)<<j for j,b in enumerate(prefix))
                oldmask=(1<<i)-1
                source=int(np.flatnonzero((labels&oldmask)==prefixval)[0])
                row=''.join(str(source>>j&1) for j in range(width))
                assert trace(row,drive,i,rule)==prefix
                first=dict(samples=i+1,forbidden_words=missing,
                           least_word=word,proper_prefix=prefix,proper_prefix_initial_row=row,
                           every_shorter_word_realized=True)
        if t+1<width:
            left=(cells<<1)|int(drive[t%len(drive)])
            cells=left^((cells|(cells>>1)) if rule==30 else (cells>>1))
            cells&=(1<<(width-t-1))-1
    # Calibrate every retained complete trace with its genuine initial row.
    for word,index in zip(words.tolist(),rows.tolist()):
        row=''.join(str(index>>j&1) for j in range(width))
        wanted=''.join(str(word>>j&1) for j in range(n))
        assert trace(row,drive,n,rule)==wanted
    return dict(drive=drive,rule=rule,initial_cells=width,initial_rows=1<<width,
                observed_samples=n,counts=history,first_missing=first,
                scalar_witnesses_replayed=len(words))


def main():
    # Uniform OR identity for two successive boundary-one updates.
    truth=[]
    for a,b,c in itertools.product((0,1),repeat=3):
        first=FWD[30](1,a,b);second=FWD[30](a,b,c)
        actual=FWD[30](1,first,second)
        assert actual==(a&(b|c))
        truth.append([a,b,c,actual])
    results=[language('0111',2,30),language('0011',6,30),language('0011',6,90)]
    assert results[0]['first_missing']['least_word']=='11'
    assert results[-1]['first_missing'] is None
    report=dict(evidence='C exact sampled cones; U any missing word excludes full binary covering',
                boundary_one_pair_identity='G1(G1(x))_1=x1 AND(x2 OR x3)',
                identity_frozen_truth_rows=truth,results=results)
    (HERE/'sampled-drive-cover-gates.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
