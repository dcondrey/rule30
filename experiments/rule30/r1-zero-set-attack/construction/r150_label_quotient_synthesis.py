"""Complete periodic-centre/aperiodic-zero-set predicate for any R150 radius.

Write T=2^a*d with d odd. For H a power of 2, divisible by 2^a and
H>=R+1, Frobenius gives the fixed-column window at H*n+p as
A_p XOR u(n)*D_p, where u(n)=v2(n+1) mod2 and the A/B pair is given
by times p,H+p. On n=d*m+j, the lookup time phase is (H*j+p) mod T,
and u(d*m+j) remains aperiodic. Hence an output column is eventually
periodic iff all these A/B labels agree; it is then purely H*d-periodic.
After imposing the centre equalities, the zero-set neighbour is
aperiodic iff some zero centre residue has unequal neighbour labels.
"""
from __future__ import annotations
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
from threading import Timer
from pysat.solvers import Glucose3
from r150_orbit_factor_synthesis import instance
from additive_exact_contexts import window,source_bit
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent


def make(radius,period,spatial):
    assert period>0
    powerpart=period&-period
    oddpart=period//powerpart
    H=max(powerpart,1<<(radius.bit_length()))
    assert H>=radius+1 and H%powerpart==0
    ids,_,_,_,gates,_,_,metadata=instance(radius,period,spatial)
    clauses=set()
    def add(raw):
        unique=set(raw)
        if not any(-v in unique for v in unique):clauses.add(tuple(sorted(unique)))
    for gate in gates:
        a,b,c,d=[ids[k] for k in gate]
        for left,mid,right in itertools.product((0,1),repeat=3):
            wanted=left^(mid|right)
            add([-a if left else a,-b if mid else b,-c if right else c,d if wanted else -d])
    selectors=[];observations=[]
    for p in range(H):
        ca,cb=[window(t,0,radius,150) for t in(p,H+p)]
        ra,rb=[window(t,1,radius,150) for t in(p,H+p)]
        for j in range(oddpart):
            residue=H*j+p
            phase=residue%period
            a,b=ids[phase,0,ca],ids[phase,0,cb]
            add([-a,b]);add([a,-b])
            c,d=ids[phase,1,ra],ids[phase,1,rb]
            selector=None
            if c!=d:
                selector=len(ids)+len(selectors)+1;selectors.append(selector)
                add([-selector,-a]);add([-selector,c,d]);add([-selector,-c,-d])
            observations.append(dict(residue=residue,source_block_residue=p,source_index_odd_class=j,
                centre_patterns=[ca,cb],neighbour_patterns=[ra,rb],selector=selector))
        for n in range(64):
            u=source_bit(n,1,150)
            assert window(H*n+p,0,radius,150)==(cb if u else ca)
            assert window(H*n+p,1,radius,150)==(rb if u else ra)
    add(selectors)
    metadata['source_block_length']=H
    metadata['lookup_period_odd_part']=oddpart
    return ids,sorted(clauses),gates,sorted(observations,key=lambda o:o['residue']),selectors,H*oddpart,metadata


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--radius',type=int,default=2)
    parser.add_argument('--period',type=int,default=4)
    parser.add_argument('--spatial',type=int,default=14)
    parser.add_argument('--seconds',type=int,default=60)
    args=parser.parse_args()
    output=HERE/f'r150-label-quotient-R{args.radius}-T{args.period}-q{args.spatial}.json'
    assert not output.exists()
    ids,clauses,gates,obs,selectors,H,metadata=make(args.radius,args.period,args.spatial)
    nvars=len(ids)+len(selectors)
    result=dict(evidence='C',radius=args.radius,lookup_period=args.period,spatial=args.spatial,source_rule=150,
        resulting_centre_period_divides=H,variables=nvars,lookup_variables=len(ids),clauses=len(clauses),contexts=len(gates),
        complete_eventual_periodicity_observation_predicate=True,observations=obs,**metadata)
    with Glucose3(bootstrap_with=clauses,with_proof=True) as solver:
        timer=Timer(args.seconds,solver.interrupt);timer.start()
        try:sat=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        result['sat']=sat
        if sat:
            model=set(solver.get_model())
            for gate in gates:
                a,b,c,d=[int(ids[k] in model) for k in gate]
                assert d==a^(b|c)
            clock=[];active=[]
            for item in obs:
                p=item['residue'];ca,cb=item['centre_patterns'];ra,rb=item['neighbour_patterns']
                c=int(ids[p%args.period,0,ca] in model)
                assert c==int(ids[p%args.period,0,cb] in model)
                clock.append(c)
                if not c and (ids[p%args.period,1,ra] in model)!=(ids[p%args.period,1,rb] in model):active.append(p)
            assert active
            result['centre_clock']=''.join(map(str,clock));result['aperiodic_zero_residues']=active
            result['lookup']=[dict(phase=p,xclass=x,pattern=s,value=int(v in model)) for(p,x,s),v in ids.items()]
            result['uniform_gate_verification']=True
        elif sat is False:
            directory=HERE/'r150-orbit-factor-certificates';directory.mkdir(exist_ok=True)
            stem=f'R{args.radius}-T{args.period}-q{args.spatial}-label-quotient'
            cnf,drup,log=[directory/(stem+ext) for ext in('.cnf','.drup','.drat-trim.log')]
            cnf.write_text(f'p cnf {nvars} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
            drup.write_text('\n'.join(solver.get_proof())+'\n')
            check=subprocess.run([drat_trim(),str(cnf),str(drup)],capture_output=True,text=True,timeout=args.seconds)
            log.write_text(check.stdout+check.stderr)
            assert check.returncode==0 and 's VERIFIED' in check.stdout
            result['proof_verified']=True
            result['files']={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in(cnf,drup,log)}
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in('lookup','files','observations')}),flush=True)


if __name__=='__main__':main()
