"""Exact fixed Rule150 orbit -> Rule30 factor synthesis, T4/q14.

The observed source neighbour is v2(t+1) mod2. On phase3 it is still
aperiodic, unlike the sparse Rule90 neighbour. The source's dyadic
central seed avoids the Rule90 all-zero-row reset obstruction.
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
from additive_exact_contexts import exact_contexts,exact_column_patterns,window,source_bit
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent


def instance(radius,period,spatial,output_rule=30,zero_phase=True):
    contexts,cm=exact_contexts(radius+1,period,spatial,150)
    centre,cenm=exact_column_patterns(radius,period,0,150)
    neighbour,nm=exact_column_patterns(radius,period,1,150)
    mask=(1<<(2*radius+1))-1
    gates=[];all_keys=set()
    for p,x,s in sorted(contexts):
        gate=((p,(x-1)%spatial,s&mask),(p,x,(s>>1)&mask),(p,(x+1)%spatial,(s>>2)&mask),((p+1)%period,x,(s^(s>>1)^(s>>2))&mask))
        gates.append(gate);all_keys.update(gate)
    ids={key:i+1 for i,key in enumerate(sorted(all_keys))}
    clocks=[len(ids)+p+1 for p in range(period)]
    polarity=len(ids)+len(clocks)+1
    clauses=set()
    def add(raw):
        unique=set(raw)
        if not any(-v in unique for v in unique):clauses.add(tuple(sorted(unique)))
    for gate in gates:
        a,b,c,d=[ids[k] for k in gate]
        for left,mid,right in itertools.product((0,1),repeat=3):
            wanted=(output_rule>>(4*left+2*mid+right))&1
            add([-a if left else a,-b if mid else b,-c if right else c,d if wanted else -d])
    for(p,s),_ in centre.items():
        g=ids[p,0,s];add([-g,clocks[p]]);add([g,-clocks[p]])
    if zero_phase:add([-clocks[-1]])
    for(p,s),_ in neighbour.items():
        if p==period-1:
            g=ids[p,1,s]
            if(s>>radius)&1:add([-g,-polarity]);add([g,polarity])
            else:add([-g,polarity]);add([g,-polarity])
    return ids,clocks,polarity,sorted(clauses),gates,centre,neighbour,dict(source_context_automaton=cm,centre_automaton=cenm,neighbour_automaton=nm)


def verify(radius,period,spatial,ids,clocks,polarity,gates,centre,neighbour,model,output_rule=30,zero_phase=True):
    for gate in gates:
        a,b,c,d=[int(ids[k] in model) for k in gate]
        assert d==((output_rule>>(4*a+2*b+c))&1)
    clock=[int(v in model) for v in clocks]
    if zero_phase:assert clock[-1]==0
    for(p,s),_ in centre.items():assert int(ids[p,0,s] in model)==clock[p]
    for(p,s),_ in neighbour.items():
        if p==period-1:assert int(ids[p,1,s] in model)==(((s>>radius)&1)^int(polarity in model))
    def value(t,x):return int(ids[t%period,x%spatial,window(t,x,radius,150)] in model)
    for t in range(64):
        for x in range(-128,129):
            a,b,c=[value(t,x+dx) for dx in(-1,0,1)]
            assert value(t+1,x)==((output_rule>>(4*a+2*b+c))&1)
        assert value(t,0)==clock[t%period]
        if t%period==period-1:assert value(t,1)==(source_bit(t,1,150)^int(polarity in model))
    return ''.join(map(str,clock))


def direct_source_replay(radius,period,spatial,contexts):
    # Direct LUT evolution independent of the binary lifting identities.
    bound=256;row={x:int(x==0) for x in range(-bound,bound+1)}
    checked=0
    for t in range(64):
        for x in range(-96,97):
            source=sum(row[x+j]<<(j+radius) for j in range(-radius,radius+1))
            assert(t%period,x%spatial,source) in contexts
            assert source==window(t,x,radius,150)
            checked+=1
        assert row[0]==1
        valuation=0;n=t+1
        while n%2==0:valuation+=1;n//=2
        assert row[1]==valuation%2
        row={x:(150>>(4*row[x-1]+2*row[x]+row[x+1]))&1 for x in range(-bound+t+1,bound-t)}
    return checked


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--radius',type=int,default=1)
    parser.add_argument('--period',type=int,default=4)
    parser.add_argument('--spatial',type=int,default=14)
    parser.add_argument('--seconds',type=int,default=60)
    args=parser.parse_args()
    output=HERE/f'r150-orbit-factor-R{args.radius}-T{args.period}-q{args.spatial}.json'
    assert not output.exists()
    ids,clocks,polarity,clauses,gates,centre,neighbour,metadata=instance(args.radius,args.period,args.spatial)
    cid,cc,cp,cclauses,cg,cce,cn,_=instance(args.radius,args.period,args.spatial,150,False)
    control={v if(s>>args.radius)&1 else -v for(p,x,s),v in cid.items()}
    control.update(cc);control.add(-cp)
    assert all(any(v in control for v in c) for c in cclauses)
    verify(args.radius,args.period,args.spatial,cid,cc,cp,cg,cce,cn,control,150,False)
    contexts,_=exact_contexts(args.radius+1,args.period,args.spatial,150)
    checked=direct_source_replay(args.radius+1,args.period,args.spatial,contexts)
    result=dict(evidence='C',radius=args.radius,period=args.period,spatial=args.spatial,source_rule=150,variables=polarity,lookup_variables=len(ids),clauses=len(clauses),contexts=len(gates),source_identity_control_verified=True,control_zero_clock_pin_omitted=True,direct_source_windows_checked=checked,**metadata)
    with Glucose3(bootstrap_with=clauses,with_proof=True) as solver:
        timer=Timer(args.seconds,solver.interrupt);timer.start()
        try:sat=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        result['sat']=sat
        if sat:
            model=set(solver.get_model())
            result['clock']=verify(args.radius,args.period,args.spatial,ids,clocks,polarity,gates,centre,neighbour,model)
            result['neighbour_polarity']=int(polarity in model)
            result['lookup']=[dict(phase=p,xclass=x,pattern=s,value=int(v in model)) for(p,x,s),v in ids.items()]
            result['uniform_gate_verification']=True
        elif sat is False:
            directory=HERE/'r150-orbit-factor-certificates';directory.mkdir(exist_ok=True)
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
