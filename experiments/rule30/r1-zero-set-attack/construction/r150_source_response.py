"""Diagnose whether exact R150 factor gates allow any source dependence.

The response condition is some actual nonzero source window whose
output differs from the allzero-source output at the same clocks.
This is weaker than the R1 kill predicate. Optional centre EP uses the
complete label quotient. No new factor radius is searched automatically.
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
from r150_label_quotient_synthesis import make
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--radius',type=int,default=8)
    parser.add_argument('--period',type=int,default=40)
    parser.add_argument('--spatial',type=int,default=8)
    parser.add_argument('--centre-ep',action='store_true')
    parser.add_argument('--seconds',type=int,default=60)
    args=parser.parse_args()
    ids,_,gates,obs,_,H,metadata=make(args.radius,args.period,args.spatial)
    clauses=set()
    def add(raw):
        unique=set(raw)
        if not any(-v in unique for v in unique):clauses.add(tuple(sorted(unique)))
    for gate in gates:
        a,b,c,d=[ids[k] for k in gate]
        for left,mid,right in itertools.product((0,1),repeat=3):
            wanted=left^(mid|right)
            add([-a if left else a,-b if mid else b,-c if right else c,d if wanted else -d])
    if args.centre_ep:
        for item in obs:
            p=item['residue']%args.period;sa,sb=item['centre_patterns']
            a,b=ids[p,0,sa],ids[p,0,sb]
            add([-a,b]);add([a,-b])
    selectors=[]
    for(p,x,s),v in ids.items():
        if s:
            baseline=ids[p,x,0]
            selector=len(ids)+len(selectors)+1;selectors.append(selector)
            add([-selector,v,baseline]);add([-selector,-v,-baseline])
    add(selectors)
    clauses=sorted(clauses);nvars=len(ids)+len(selectors)
    suffix='-centre-ep' if args.centre_ep else ''
    stem=f'r150-source-response-R{args.radius}-T{args.period}-q{args.spatial}{suffix}'
    output=HERE/(stem+'.json');assert not output.exists()
    result=dict(evidence='C',radius=args.radius,period=args.period,spatial=args.spatial,centre_ep_required=args.centre_ep,
        variables=nvars,lookup_variables=len(ids),clauses=len(clauses),contexts=len(gates),**metadata)
    with Glucose3(bootstrap_with=clauses,with_proof=True) as solver:
        timer=Timer(args.seconds,solver.interrupt);timer.start()
        try:sat=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        result['sat']=sat
        if sat:
            model=set(solver.get_model())
            for gate in gates:
                a,b,c,d=[int(ids[k] in model) for k in gate];assert d==a^(b|c)
            responses=[dict(phase=p,xclass=x,pattern=s,value=int(v in model),baseline=int(ids[p,x,0] in model))
                for(p,x,s),v in ids.items() if(v in model)!=(ids[p,x,0] in model)]
            assert responses
            result['source_responses']=responses
            result['background_rows']=[sum(int(ids[p,x,0] in model)<<x for x in range(args.spatial)) for p in range(args.period)]
            result['lookup']=[dict(phase=p,xclass=x,pattern=s,value=int(v in model)) for(p,x,s),v in ids.items()]
            result['centre_ep_actual']=all((ids[item['residue']%args.period,0,item['centre_patterns'][0]] in model)==(ids[item['residue']%args.period,0,item['centre_patterns'][1]] in model) for item in obs)
            if args.centre_ep:assert result['centre_ep_actual']
        elif sat is False:
            directory=HERE/'r150-orbit-factor-certificates';directory.mkdir(exist_ok=True)
            cnf,drup,log=[directory/(stem+ext) for ext in('.cnf','.drup','.drat-trim.log')]
            cnf.write_text(f'p cnf {nvars} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
            drup.write_text('\n'.join(solver.get_proof())+'\n')
            check=subprocess.run([drat_trim(),str(cnf),str(drup)],capture_output=True,text=True,timeout=args.seconds)
            log.write_text(check.stdout+check.stderr)
            assert check.returncode==0 and 's VERIFIED' in check.stdout
            result['proof_verified']=True
            result['files']={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in(cnf,drup,log)}
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in('lookup','files','source_responses')}),flush=True)


if __name__=='__main__':main()
