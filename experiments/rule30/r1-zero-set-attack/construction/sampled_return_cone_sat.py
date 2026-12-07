"""Specified sampled-word cones for longer returns of one periodic drive."""
import itertools
import json
from pathlib import Path
import subprocess
from threading import Timer
import time

from pysat.solvers import Glucose3
from memory2_pair_extension import FWD
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent


def cone(drive,stride,n,rule=30):
    times=list(range(0,stride*n,stride));width=times[-1]+1
    row=list(range(1,width+1));variables=width;clauses=[];samplevars=[]
    for t in range(width):
        if t in times:samplevars.append(row[0])
        following=list(range(variables+1,variables+len(row)))
        variables+=len(following)
        for j,out in enumerate(following):
            inputs=([row[j-1]] if j else [])+[row[j],row[j+1]]
            for bits in itertools.product((0,1),repeat=len(inputs)):
                triple=bits if j else (int(drive[t%len(drive)]),*bits)
                clauses.append([-v if b else v for v,b in zip(inputs,bits)]+
                               [out if FWD[rule](*triple) else -out])
        row=following
    return width,variables,clauses,samplevars


def forward(initial,drive,stride,n,rule):
    row=list(map(int,initial));answer=[]
    for t in range((n-1)*stride+1):
        if t%stride==0:answer.append(str(row[0]))
        row=[FWD[rule](int(drive[t%len(drive)]) if j==0 else row[j-1],row[j],row[j+1])
             for j in range(len(row)-1)]
    return ''.join(answer)


def certificate(drive,stride,word):
    width,variables,clauses,samples=cone(drive,stride,len(word))
    clauses += [[v if b=='1' else -v] for v,b in zip(samples,word)]
    with Glucose3(bootstrap_with=clauses,with_proof=True) as solver:
        assert solver.solve() is False
        proof=solver.get_proof()
    stem=HERE/f'sampled-return-{drive}-s{stride}-{word}'
    cnf,drup,log=[stem.with_suffix(ext) for ext in ('.cnf','.drup','.log')]
    cnf.write_text(f'p cnf {variables} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
    drup.write_text('\n'.join(proof)+'\n')
    checked=subprocess.run([drat_trim(),str(cnf),str(drup)],
                           capture_output=True,text=True,timeout=60)
    log.write_text(checked.stdout+checked.stderr)
    assert checked.returncode==0 and 's VERIFIED' in checked.stdout
    _,_,control,svars=cone(drive,stride,len(word),90)
    with Glucose3(bootstrap_with=control) as solver:
        assert solver.solve(assumptions=[v if b=='1' else -v for v,b in zip(svars,word)])
        model=set(solver.get_model());initial=''.join(str(int(q in model)) for q in range(1,width+1))
        assert forward(initial,drive,stride,len(word),90)==word
    return dict(initial_cells=width,variables=variables,clauses=len(clauses),proof_verified=True,
                cnf=str(cnf),drup=str(drup),log=str(log),rule90_initial_right_row=initial)


def screen(drive,stride,max_samples=6,seconds=60):
    assert stride%len(drive)==0 and drive[0]=='0'
    width,variables,clauses,samples=cone(drive,stride,max_samples)
    start=time.monotonic();records=[];missing=None;status='all tested words SAT'
    with Glucose3(bootstrap_with=clauses) as solver:
        timer=Timer(seconds,solver.interrupt);timer.start()
        try:
            for n in range(1,max_samples+1):
                passed=0
                for bits in itertools.product('01',repeat=n):
                    word=''.join(bits)
                    sat=solver.solve_limited(assumptions=[v if b=='1' else -v for v,b in zip(samples,word)],
                                              expect_interrupt=True)
                    if sat is not True:
                        status='missing word' if sat is False else 'time cap'
                        missing=word if sat is False else None
                        break
                    model=set(solver.get_model());actualwidth=(n-1)*stride+1
                    initial=''.join(str(int(q in model)) for q in range(1,actualwidth+1))
                    assert forward(initial,drive,stride,n,30)==word
                    passed+=1
                    records.append(dict(word=word,initial_right_row=initial))
                print(json.dumps(dict(drive=drive,stride=stride,samples=n,sat_words=passed,
                                      status=status,first_missing=missing)),flush=True)
                if status!='all tested words SAT':break
        finally:timer.cancel()
    result=dict(evidence='C finite specified cones, not a realization theorem',drive=drive,stride=stride,
                max_samples=max_samples,status=status,first_missing=missing,seconds=time.monotonic()-start,
                SAT_models=records)
    if missing:result['certificate']=certificate(drive,stride,missing)
    return result


def main():
    cases=[screen('0011',4,3),screen('0011',8,6)]
    truth=[]
    for a,b in itertools.product((0,1),repeat=2):
        for r,u,v in itertools.product((0,1),repeat=3):
            observed=FWD[30](b,FWD[30](a,r,u),FWD[30](r,u,v))
            expected=((r|u|v) if a==0 else (r&(u|v)))^(a^b)
            assert observed==expected
            truth.append([a,b,r,u,v,observed])
    report=dict(two_step_boundary_truth_rows=truth,cases=cases)
    (HERE/'sampled-return-cone-sat.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps([{k:v for k,v in case.items() if k!='SAT_models'} for case in cases],indent=2))


if __name__=='__main__':main()
