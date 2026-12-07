"""Exact degree-three span at depth twelve; retain a formula or parity witness."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import time
from mask_affinity import bits,word,reconstruct,scalar_row

BASE=Path(__file__).resolve().parent
K=12
LIMIT=(1<<K)-1
TERMS=[sum(1<<i for i in indices) for degree in range(4)
       for indices in combinations(range(K),degree)]
assert len(TERMS)==299


def mask_for(center,seed):
    row=seed
    mask=0
    for t in range(K):
        c=(center>>t)&1
        mask |= ((1^c)&row&1)<<t
        row=(((row<<1)|c)^(row|(row>>1)))&LIMIT
    return mask


def reconstruct_bit(center,mask):
    right=center
    left=((center>>1)^center^mask)&LIMIT
    for depth in range(2,K+1):
        left,right=((left>>1)^(left|right))&((1<<(K+1-depth))-1),left
    return left


def observations(center):
    obs={}
    for seed in range(1<<K):
        mask=mask_for(center,seed)
        if mask not in obs:
            obs[mask]=(reconstruct_bit(center,mask),seed)
    return obs


def span(obs,features):
    pivots={}
    for mask,(value,_) in sorted(obs.items()):
        row=features[mask]
        source=1<<mask
        while row:
            pivot=row.bit_length()-1
            if pivot not in pivots:
                pivots[pivot]=(row,value,source)
                break
            old,old_value,old_source=pivots[pivot]
            row^=old
            value^=old_value
            source^=old_source
        else:
            if value:
                return dict(status='obstruction',rank=len(pivots),
                            masks=[i for i in range(1<<K) if source&(1<<i)])
    formula=0
    for pivot,(row,value,_) in sorted(pivots.items()):
        if ((row&formula).bit_count()&1)^value:
            formula |= 1<<pivot
    assert all(((features[mask]&formula).bit_count()&1)==value
               for mask,(value,_) in obs.items())
    terms=[term for j,term in enumerate(TERMS) if formula&(1<<j)]
    return dict(status='fits',rank=len(pivots),formula_terms=terms)


def replay(center,obs,masks):
    c=bits(center,K+1)
    out=[]
    for mask in masks:
        expected,seed=obs[mask]
        z=bits(mask,K)
        left=reconstruct(c,z)
        assert left[-1]==expected
        initial=({0} if center&1 else set()) | {-j for j,v in enumerate(left,1) if v} | {
            j+1 for j in range(K) if seed&(1<<j)}
        row=initial.copy()
        for t in range(K+1):
            assert int(0 in row)==c[t]
            if t<K:
                assert int(0 not in row and 1 in row)==z[t]
                row=scalar_row(row)
        out.append(dict(mask=word(z),right_seed=word(bits(seed,K)),value=expected,
                        initial_left=word(left),initial_ones=sorted(initial),scalar_replay=True))
    for term in TERMS:
        assert sum((mask&term)==term for mask in masks)%2==0
    assert sum(obs[mask][0] for mask in masks)%2==1
    return out


def run():
    start=time.monotonic()
    features=[sum(1<<j for j,term in enumerate(TERMS) if mask&term==term)
              for mask in range(1<<K)]
    preferred=sum(int(c)<<i for i,c in enumerate('011001001001'))
    order=[preferred]+[c for c in range(1<<K) if c!=preferred]
    results=[]
    obstruction=None
    last_update=start
    for center in order:
        obs=observations(center)
        result=span(obs,features)
        result.update(center_code=center,center=word(bits(center,K+1)),realizable_masks=len(obs),
                      right_seed_prefixes=1<<K)
        if result['status']=='obstruction':
            result['witnesses']=replay(center,obs,result['masks'])
            obstruction=result
        results.append(result)
        if len(results)==1 or obstruction or time.monotonic()-last_update>20:
            print(json.dumps(dict(centers_completed=len(results),center=result['center'],
                    status=result['status'],realizable_masks=len(obs),rank=result['rank'],
                    elapsed_seconds=round(time.monotonic()-start,2))),flush=True)
            last_update=time.monotonic()
        if obstruction:
            break
    out=dict(depth=K,maximum_tested_degree=3,feature_count=len(TERMS),
             feature_monomials=TERMS,center_order='preferred 011001001001, then increasing little-endian code',
             centers_completed=len(results),all_centers_completed=len(results)==1<<K,
             center_seed_pairs=len(results)*(1<<K),first_obstruction=obstruction,
             results=results,elapsed_seconds=round(time.monotonic()-start,3),
             code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             scope='Exact cubic span on complete realizable mask sets at depth twelve. No cube-shape restriction and no higher-depth or trace theorem.')
    BASE.joinpath('mask_cubic_span.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('results','feature_monomials','first_obstruction')},indent=2))
    if obstruction:
        print(json.dumps(obstruction,indent=2))


if __name__=='__main__':
    run()
