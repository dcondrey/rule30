"""Complete all-length mortality certificate for exact two-step capacity <=17.

Combines an independently checked regular-language classification with every
singleton and periodic-family guard certificate. No bounded prefix of k is
used to infer an all-k statement. All retained source hashes are checked.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from collections import Counter
from itertools import product

from aperiodic_mortality_audit import load_oracle,oracle_step,repeats
from capacity_language_decomposition import verify_language
from bounded_capacity_language import root,capped_edge,terminal
from verify_six_ancestor_family import verify_family

HERE=Path(__file__).resolve().parent


def verify_small_originals(oracle,max_length=7):
    """Cross-check the inverse counted automaton against frozen forward rows."""
    originals=fibers=0
    for length in range(1,max_length+1):
        counts=Counter()
        for head in (2,3):
            for tail in product(range(4),repeat=length-1):
                originals+=1
                first=oracle_step((head,)+tail,oracle)
                if first is None:continue
                second=oracle_step(first[0],oracle)
                if second is None:continue
                counts[(first[1],second[1],second[0])]+=1
        for (s0,s1,endpoint),count in counts.items():
            bulk=endpoint[:-2]
            assert endpoint[-2:]==(3*s1,3-s1)
            state=root(bulk[0]-2)
            for symbol in bulk[1:]:state=capped_edge(state,symbol,17)
            actual={a:c for a,b,c in terminal(state,17) if b==s1}.get(s0)
            assert actual==(count if count<=17 else None)
            fibers+=1
    return {'max_original_length':max_length,'originals':originals,
            'exact_nonempty_fibers_checked':fibers,'frozen_forward_vs_counted_inverse':True}


def main():
    started=time.monotonic()
    language=HERE/'capacity-17-language.json'
    classification=json.loads(language.read_text())
    for name,digest in classification['source_sha256'].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest,('stale source',name)
    assert classification['capacity_cap']==17
    patterns=classification['patterns']
    assert verify_language(17,patterns)==classification['verification']
    oracle=load_oracle();small_originals=verify_small_originals(oracle);proofs=[]
    for i,pattern in enumerate(patterns):
        stars=[j for j,x in enumerate(pattern['parts']) if isinstance(x,dict)]
        assert len(stars)<=1
        initial=pattern['scalars']
        if not stars:
            endpoint=''.join(pattern['parts'])+pattern['birth_suffix']
            word=tuple(map(int,endpoint));tape=initial
            for _ in range(64):
                result=oracle_step(word,oracle)
                if result is None:break
                word,scalar=result;tape+=str(scalar)
            else:raise RuntimeError('Singleton lifetime cap')
            proof={'kind':'singleton','endpoint':endpoint,'tape':tape,
                   'N_max':len(tape),'D_max':repeats(tape),'independent_oracle':True}
        else:
            j=stars[0];prefix=''.join(pattern['parts'][:j]);body=pattern['parts'][j]['repeat']
            suffix=''.join(pattern['parts'][j+1:])+pattern['birth_suffix']
            target=HERE/f'capacity17-family-{i:02d}.json'
            subprocess.run([sys.executable,str(HERE/'six_ancestor_family_certificate.py'),
                            '--prefix',prefix,'--body',body,'--suffix',suffix,'--initial-tape',initial,
                            '--output',str(target)],check=True,stdout=subprocess.DEVNULL)
            primary=json.loads(target.read_text())
            if not primary['uniform_family_mortality_proved']:
                raise RuntimeError(f'Unclosed family {i}; no uniform capacity conclusion')
            independent=verify_family(target,verbose=False)
            proof={'kind':'periodic_family','prefix':prefix,'body':body,'suffix':suffix,
                   'N_max':independent['max_original_successful_updates'],
                   'D_max':independent['max_original_repeats'],
                   'attaining_k':independent['attained_at_k'],'attaining_tape':independent['sharp_tape'],
                   'primary_certificate':target.name,'independent':independent}
        proof.update(pattern_index=i,initial_scalars=initial,capacity=pattern['capacity'])
        proofs.append(proof)
        print(json.dumps({k:v for k,v in proof.items() if k!='independent'}),flush=True)
    N=max(p['N_max'] for p in proofs);D=max(p['D_max'] for p in proofs)
    assert (N,D)==(24,14)
    out={'uniform_capacity_bound_proved':True,'capacity_cap':17,'N_max':N,'D_max':D,
         'both_bounds_sharp':True,'classification':classification['verification'],'family_proofs':proofs,
         'small_originals':small_originals,
         'scope':'Every legal original surviving its first two guards with exact original two-step fiber Q_2<=17, at every original length. No unrestricted mortality or prize conclusion.',
         'source_sha256':{p.relative_to(HERE).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in
                          (Path(__file__),language,HERE/'capacity_language_decomposition.py',
                           HERE/'verify_six_ancestor_family.py',HERE/'panel/cert33.py',
                           HERE/'bounded_capacity_language.py',HERE/'aperiodic_mortality_audit.py',
                           HERE/'six_ancestor_family_orbit.cpp',HERE/'six_ancestor_family_certificate.py',
                           HERE/'cumulative_history_transfer.py')},
         'seconds':time.monotonic()-started}
    (HERE/'capacity17-mortality-certificate.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('family_proofs','source_sha256')}),flush=True)


if __name__=='__main__':main()
