"""Independent all-length verification by frozen spatial row scans.

Unlike the primary column-orbit engine, this builds two whole spatial periods
and evolves bulk rows with unchanged panel/cert33.py. Every chronological
guard, birth suffix and repetition-count residue is checked simultaneously.
No primary column_step or signature function is used.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import time

import numpy as np

HERE=Path(__file__).resolve().parent


def verify_family(primary_path, verbose=True):
    started=time.monotonic()
    primary_path=Path(primary_path)
    cert=json.loads(primary_path.read_text())
    assert cert['uniform_family_mortality_proved']
    for name,digest in cert['sources'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,('stale source',name)
    rows=cert['rows']
    assert [r['depth'] for r in rows]==list(range(1,len(rows)+1))
    period=max(r['period_or_steps'] for r in rows)
    spec=importlib.util.spec_from_file_location('independent_frozen_family',HERE/'panel/cert33.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    prefix=tuple(map(int,cert['prefix']));body=tuple(map(int,cert['body']))
    symbols=prefix+body*(2*period)
    aa=[x>>1 for x in symbols];bb=[x&1 for x in symbols]
    del symbols
    suffix=[(np.full(period,x>>1,dtype=np.uint8),np.full(period,x&1,dtype=np.uint8))
            for x in map(int,cert['suffix'])]
    positions=len(prefix)-1+len(body)*np.arange(period)
    previous_bulk_high=np.asarray(aa,dtype=np.uint8)[positions].copy()
    alive=np.ones(period,dtype=bool)
    initial=cert['initial_scalar_tape']
    assert initial and len(initial)+len(rows)<=63
    tapes=np.full(period,int(initial,2),dtype=np.uint64)
    repeat_counts=np.full(period,sum(a==b for a,b in zip(initial,initial[1:])),dtype=np.uint16)
    last_scalar=np.full(period,int(initial[-1]),dtype=np.uint8)
    max_repeats=int(repeat_counts[0])
    results=[]
    for row in rows:
        n=row['depth'];p=row['period_or_steps']
        assert row['closed'] and period%p==0
        aa,bb,_,_=mod.direct_step(aa,bb,1)
        aa.pop();bb.pop()  # bulk scan only; birth suffix is handled exactly below.
        a=np.asarray(aa,dtype=np.uint8);b=np.asarray(bb,dtype=np.uint8)
        # At the end of each repeated block, both components return with the claimed
        # period. Lower components were checked in preceding layers.
        ends=len(prefix)-1+len(body)*np.arange(2*p+1)
        assert np.array_equal(a[ends[:p+1]],a[ends[p:2*p+1]])
        assert np.array_equal(b[ends[:p+1]],b[ends[p:2*p+1]])
        u=a[positions].copy();v=b[positions].copy()
        prev=previous_bulk_high
        next_suffix=[]
        for tail_a,tail_b in suffix:
            v=v^(prev|tail_b)
            u=u^(v|tail_a)
            next_suffix.append((u,v))
            prev=tail_a
        alive &= u==v
        repeat_counts += (v==last_scalar)
        tapes=(tapes<<1)|v.astype(np.uint64)
        last_scalar=v
        if alive.any():max_repeats=max(max_repeats,int(repeat_counts[alive].max()))
        expected=np.zeros(period,dtype=bool)
        for k,tape in row['accepted_residues'].items():
            k=int(k);expected[k::p]=True
            assert np.all(v[k::p]==int(tape[-1]))
            assert np.all(tapes[k::p]==int(initial+tape,2)),('incorrect complete tape',n,k)
        assert np.array_equal(alive,expected),(n,int(alive.sum()),int(expected.sum()))
        suffix=next_suffix+[(np.ones(period,dtype=np.uint8),1^v)]
        previous_bulk_high=a[positions].copy()
        results.append({'depth':n,'period':p,'surviving_global_residues':int(alive.sum()),
                        'two_complete_bulk_periods_verified':True,'all_guards_verified':True})
        if verbose:print(json.dumps(results[-1]),flush=True)
    assert not alive.any()
    assert max_repeats==cert['max_original_repeats']
    sharp=rows[-2]['accepted_residues'] if len(rows)>1 else {'0':''}
    sharp_k,tail=max(sharp.items(),key=lambda kv:sum(x==y for x,y in zip(initial+kv[1],(initial+kv[1])[1:])))
    tape=initial+tail
    assert len(tape)==cert['max_original_successful_updates']
    assert sum(x==y for x,y in zip(tape,tape[1:]))==cert['max_original_repeats']
    out={'uniform_family_mortality_verified':True,'family':cert['prefix']+'('+cert['body']+')^k'+cert['suffix']+', all integers k>=0',
         'max_original_successful_updates':cert['max_original_successful_updates'],
         'max_original_repeats':cert['max_original_repeats'],
         'attained_at_k':int(sharp_k),'sharp_tape':tape,
         'independent_engine':'frozen panel/cert33.py full spatial bulk rows + explicit birth suffixes',
         'global_spatial_period':period,'rows':results,
         'source_sha256':{str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (Path(__file__),HERE/'panel/cert33.py',primary_path)},
         'seconds':time.monotonic()-started,
         'scope':'Uniform theorem for this family, not general mortality or P1.'}
    return out


def main():
    out=verify_family(HERE/'six-ancestor-family-certificate.json')
    assert out['max_original_successful_updates']==24 and out['max_original_repeats']==14
    assert out['attained_at_k']==816932
    out.update(sharp_original='20001 0^1633864',sharp_original_length=1633869)
    (HERE/'six-ancestor-family-independent.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('rows','source_sha256')}),flush=True)


if __name__=='__main__':main()
