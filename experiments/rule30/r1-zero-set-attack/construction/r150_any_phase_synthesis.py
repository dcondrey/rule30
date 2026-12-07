"""Complete aperiodic-output condition for Rule150 factors of radius <=3.

At t=4n+p the x=1 radius-R window, R<=3, is a function only of
u(n)=v2(n+1) mod2. A phase has one or two actual patterns. Its output
is aperiodic exactly when the two pattern labels differ. Therefore the
zero-set trace is aperiodic iff some zero clock phase has two unequal
labels. No copying of the original central source bit is imposed.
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
from r150_orbit_factor_synthesis import instance,verify
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent


def make(radius):
    assert 1<=radius<=3
    ids,clocks,_,_,gates,centre,neighbour,metadata=instance(radius,4,14)
    clauses=set()
    def add(raw):
        unique=set(raw)
        if not any(-v in unique for v in unique):clauses.add(tuple(sorted(unique)))
    for gate in gates:
        a,b,c,d=[ids[k] for k in gate]
        for left,mid,right in itertools.product((0,1),repeat=3):
            wanted=left^(mid|right)
            add([-a if left else a,-b if mid else b,-c if right else c,d if wanted else -d])
    for(p,s),_ in centre.items():
        g=ids[p,0,s];add([-g,clocks[p]]);add([g,-clocks[p]])
    selectors=[];phase_pairs={}
    for p in range(4):
        patterns=sorted(s for phase,s in neighbour if phase==p)
        assert len(patterns) in(1,2)
        if len(patterns)==2:
            selector=len(ids)+len(clocks)+len(selectors)+1
            selectors.append(selector)
            a,b=[ids[p,1,s] for s in patterns]
            add([-selector,-clocks[p]])
            add([-selector,a,b])
            add([-selector,-a,-b])
            phase_pairs[p]=patterns
    add(selectors)
    return ids,clocks,sorted(clauses),gates,centre,neighbour,selectors,phase_pairs,metadata


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--radius',type=int,default=2)
    parser.add_argument('--seconds',type=int,default=60)
    args=parser.parse_args()
    output=HERE/f'r150-any-zero-phase-R{args.radius}-T4-q14.json'
    assert not output.exists()
    ids,clocks,clauses,gates,centre,neighbour,selectors,pairs,metadata=make(args.radius)
    nvars=len(ids)+len(clocks)+len(selectors)
    result=dict(evidence='C',radius=args.radius,period=4,spatial=14,source_rule=150,variables=nvars,lookup_variables=len(ids),clauses=len(clauses),contexts=len(gates),aperiodic_observation_pairs=pairs,complete_aperiodicity_condition_for_radius_at_most3=True,**metadata)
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
            clock=[int(v in model) for v in clocks]
            for(p,s),_ in centre.items():assert int(ids[p,0,s] in model)==clock[p]
            active=[p for p,(a,b) in pairs.items() if not clock[p] and (ids[p,1,a] in model)!=(ids[p,1,b] in model)]
            assert active
            result['clock']=''.join(map(str,clock));result['aperiodic_zero_phases']=active
            result['lookup']=[dict(phase=p,xclass=x,pattern=s,value=int(v in model)) for(p,x,s),v in ids.items()]
            result['uniform_gate_verification']=True
        elif sat is False:
            directory=HERE/'r150-orbit-factor-certificates';directory.mkdir(exist_ok=True)
            stem=f'R{args.radius}-T4-q14-any-zero-phase'
            cnf,drup,log=[directory/(stem+ext) for ext in('.cnf','.drup','.drat-trim.log')]
            cnf.write_text(f'p cnf {nvars} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
            drup.write_text('\n'.join(solver.get_proof())+'\n')
            check=subprocess.run([drat_trim(),str(cnf),str(drup)],capture_output=True,text=True,timeout=args.seconds)
            log.write_text(check.stdout+check.stderr)
            assert check.returncode==0 and 's VERIFIED' in check.stdout
            result['proof_verified']=True
            result['files']={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in(cnf,drup,log)}
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in('lookup','files')}),flush=True)


if __name__=='__main__':main()
