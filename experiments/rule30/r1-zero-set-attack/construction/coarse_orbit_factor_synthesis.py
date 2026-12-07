"""Exact overlapping two-scale factor on the Rule90 lone-seed orbit.

Output lookup g(t mod T,x mod q,z90(floor(t/2),floor(x/2)+[-R..R])).
This uses a coarser space-time scale, not a larger ordinary local radius.
The source has exactly verified carry-automaton context closure.  The
centre is pinned periodic for t>=2 and at phase T-1 the neighbour copies
or complements the fine Rule90 bit, with one globally chosen polarity.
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
from r90_exact_contexts import context, exact_contexts, exact_column_patterns, rule90
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent


def instance(radius,period,spatial,output_rule=30):
    assert radius>=1 and period%2==0 and spatial%2==0
    source_contexts,source_metadata=exact_contexts(radius+1,period//2,spatial//2)
    centre_patterns,centre_metadata=exact_column_patterns(radius,period//2,0,exclude_t0=True)
    mask=(1<<(2*radius+1))-1
    gates=[]
    all_keys=set()
    for (coarse_phase,coarse_x,source) in sorted(source_contexts):
        for et,ex in itertools.product((0,1),repeat=2):
            phase,xclass=2*coarse_phase+et,2*coarse_x+ex
            middle=(source>>1)&mask
            left=middle if ex else source&mask
            right=(source>>2)&mask if ex else middle
            future=(source^(source>>2))&mask if et else middle
            gate=((phase,(xclass-1)%spatial,left),(phase,xclass,middle),(phase,(xclass+1)%spatial,right),((phase+1)%period,xclass,future))
            gates.append(gate)
            all_keys.update(gate)
    ids={key:i+1 for i,key in enumerate(sorted(all_keys))}
    clocks=[len(ids)+p+1 for p in range(period)]
    polarity=len(ids)+len(clocks)+1
    clauses=set()
    def add(clause):
        unique=set(clause)
        if not any(-v in unique for v in unique):clauses.add(tuple(sorted(unique)))
    for gate in gates:
        a,b,c,d=[ids[key] for key in gate]
        for left,mid,right in itertools.product((0,1),repeat=3):
            wanted=(output_rule>>(4*left+2*mid+right))&1
            add([-a if left else a,-b if mid else b,-c if right else c,d if wanted else -d])
    for (coarse_phase,source),_ in centre_patterns.items():
        for et in (0,1):
            phase=2*coarse_phase+et
            g=ids[phase,0,source]
            add([-g,clocks[phase]])
            add([g,-clocks[phase]])
        phase=2*coarse_phase+1
        if phase==period-1:
            g=ids[phase,1,source]
            wanted=((source>>radius)^(source>>(radius+1)))&1
            if wanted:
                add([-g,-polarity]);add([g,polarity])
            else:
                add([-g,polarity]);add([g,-polarity])
    add([-clocks[-1]])
    return ids,clocks,polarity,sorted(clauses),gates,centre_patterns,dict(global_context_automaton=source_metadata,centre_pattern_automaton=centre_metadata)


def value(radius,period,spatial,ids,model,t,x):
    return int(ids[t%period,x%spatial,context(t//2,x//2,radius)] in model)


def verify(radius,period,spatial,ids,clocks,polarity,gates,centre,model,output_rule=30):
    for gate in gates:
        a,b,c,d=[int(ids[key] in model) for key in gate]
        assert d==((output_rule>>(4*a+2*b+c))&1)
    clock=[int(v in model) for v in clocks]
    assert clock[-1]==0
    for (p,s),_ in centre.items():
        for et in(0,1):assert int(ids[2*p+et,0,s] in model)==clock[2*p+et]
        if 2*p+1==period-1:
            assert int(ids[2*p+1,1,s] in model)==((((s>>radius)^(s>>(radius+1)))&1)^int(polarity in model))
    for t in range(128):
        for x in range(-256,257):
            a,b,c=[value(radius,period,spatial,ids,model,t,x+dx) for dx in(-1,0,1)]
            assert value(radius,period,spatial,ids,model,t+1,x)==((output_rule>>(4*a+2*b+c))&1)
        if t>=2:assert value(radius,period,spatial,ids,model,t,0)==clock[t%period]
        if t%period==period-1:assert value(radius,period,spatial,ids,model,t,1)==(rule90(t,1)^int(polarity in model))
    return ''.join(map(str,clock))


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--radius',type=int,default=1)
    parser.add_argument('--period',type=int,default=4)
    parser.add_argument('--spatial',type=int,default=14)
    parser.add_argument('--seconds',type=int,default=60)
    args=parser.parse_args()
    output=HERE/f'coarse-orbit-factor-R{args.radius}-T{args.period}-q{args.spatial}.json'
    assert not output.exists()
    ids,clocks,polarity,clauses,gates,centre,metadata=instance(args.radius,args.period,args.spatial)
    cid,cc,cp,cclauses,cg,ccentre,_=instance(args.radius,args.period,args.spatial,90)
    control=set()
    for (p,x,s),v in cid.items():
        if p%2!=x%2:wanted=0
        elif p%2==0:wanted=(s>>args.radius)&1
        else:wanted=((s>>args.radius)^(s>>(args.radius+1)))&1
        control.add(v if wanted else -v)
    control.update(-v for v in cc);control.add(-cp)
    assert all(any(v in control for v in c) for c in cclauses)
    verify(args.radius,args.period,args.spatial,cid,cc,cp,cg,ccentre,control,90)
    result=dict(evidence='C',radius=args.radius,period=args.period,spatial=args.spatial,scale=2,variables=polarity,lookup_variables=len(ids),clauses=len(clauses),contexts=len(gates),rule90_reconstruction_control_verified=True,**metadata)
    with Glucose3(bootstrap_with=clauses,with_proof=True) as solver:
        timer=Timer(args.seconds,solver.interrupt);timer.start()
        try:sat=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        result['sat']=sat
        if sat:
            model=set(solver.get_model())
            result['clock']=verify(args.radius,args.period,args.spatial,ids,clocks,polarity,gates,centre,model)
            result['neighbour_polarity']=int(polarity in model)
            result['lookup']=[dict(phase=p,xclass=x,pattern=s,value=int(v in model)) for (p,x,s),v in ids.items()]
            result['uniform_gate_verification']=True
        elif sat is False:
            directory=HERE/'coarse-orbit-factor-certificates';directory.mkdir(exist_ok=True)
            stem=f'R{args.radius}-T{args.period}-q{args.spatial}'
            cnf,drup,log=[directory/(stem+ext) for ext in('.cnf','.drup','.drat-trim.log')]
            cnf.write_text(f'p cnf {polarity} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
            drup.write_text('\n'.join(solver.get_proof())+'\n')
            check=subprocess.run([drat_trim(),str(cnf),str(drup)],capture_output=True,text=True,timeout=args.seconds)
            log.write_text(check.stdout+check.stderr)
            assert check.returncode==0 and 's VERIFIED' in check.stdout
            result['proof_verified']=True
            result['files']={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in(cnf,drup,log)}
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in('lookup','files')}),flush=True)


if __name__=='__main__':main()
