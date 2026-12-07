"""Rebuild sampled cones independently, replay witnesses, verify saved DRUP."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
RULE30=HERE.parents[1]
sys.path[:0]=[str(RULE30/'ladder'),str(RULE30/'ladder-rung2'),str(RULE30/'p1-period2-invariant')]
from ladder import FWD
from controls import rule90_control
assert hashlib.sha256((RULE30/'ladder'/'ladder.py').read_bytes()).hexdigest()=='589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'

def gate(a,b,c,rule):
    return a^(b|c) if rule==30 else a^c

def direct(initial,drive,stride,n,rule):
    row=list(map(int,initial));observed=[];checks=0
    for t in range((n-1)*stride+1):
        if t%stride==0:observed.append(str(row[0]))
        nextrow=[]
        for x in range(1,len(row)):
            a=int(drive[t%len(drive)]) if x==1 else row[x-2]
            b,c=row[x-1:x+1];value=gate(a,b,c,rule)
            assert value==FWD[rule](a,b,c);checks+=1;nextrow.append(value)
        row=nextrow
    return ''.join(observed),checks

def rebuild(drive,stride,word):
    width=(len(word)-1)*stride+1
    ids={};count=0
    for t in range(width):
        for x in range(1,width-t+1):count+=1;ids[t,x]=count
    clauses=[]
    for t in range(width-1):
        for x in range(1,width-t):
            output=ids[t+1,x]
            sources=([ids[t,x-1]] if x>1 else [])+[ids[t,x],ids[t,x+1]]
            for bits in itertools.product((0,1),repeat=len(sources)):
                inputs=bits if x>1 else (int(drive[t%len(drive)]),*bits)
                clause=[v if value==0 else -v for v,value in zip(sources,bits)]
                clause.append(output if gate(*inputs,30) else -output);clauses.append(clause)
    clauses.extend([[ids[stride*i,1] if b=='1' else -ids[stride*i,1]] for i,b in enumerate(word)])
    return width,count,clauses

def main():
    report=json.loads((HERE/'sampled-return-cone-sat.json').read_text());results=[];frozen_cells=0
    for case in report['cases']:
        drive,stride,word=case['drive'],case['stride'],case['first_missing']
        assert drive[0]=='0' and stride%len(drive)==0
        width,variables,clauses=rebuild(drive,stride,word)
        text=f'p cnf {variables} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)
        cert=case['certificate'];cnf=Path(cert['cnf']);proof=Path(cert['drup'])
        assert cnf.read_text()==text
        checked=subprocess.run([drat_trim(),str(cnf),str(proof)],capture_output=True,text=True,timeout=30)
        assert checked.returncode==0 and 's VERIFIED' in checked.stdout
        expected=[]
        for n in range(1,len(word)+1):
            for bits in itertools.product('01',repeat=n):
                w=''.join(bits)
                if w==word:break
                expected.append(w)
        assert expected==[r['word'] for r in case['SAT_models']]
        for model in case['SAT_models']:
            observed,cells=direct(model['initial_right_row'],drive,stride,len(model['word']),30)
            assert observed==model['word'];frozen_cells+=cells
        observed,cells=direct(cert['rule90_initial_right_row'],drive,stride,len(word),90)
        assert observed==word;frozen_cells+=cells
        results.append(dict(drive=drive,stride=stride,missing_word=word,initial_cells=width,variables=variables,
                            clauses=len(clauses),cnf_sha256=hashlib.sha256(cnf.read_bytes()).hexdigest(),
                            drup_sha256=hashlib.sha256(proof.read_bytes()).hexdigest(),DRUP_independently_verified=True,
                            preceding_SAT_words_independently_replayed=len(expected),rule90_same_word_verified=True))
    for a,b,r,u,v,value in report['two_step_boundary_truth_rows']:
        assert value==gate(b,gate(a,r,u,30),gate(r,u,v,30),30)
        assert value==((r|u|v) if a==0 else (r&(u|v)))^(a^b)
    controls=rule90_control(6)
    assert all(r['L90_bijective'] and r['torus_ok'] for r in controls)
    result=dict(evidence='C independently rebuilt finite specified cones and checked DRUP; U full-cover exclusion follows from forbidden finite sampled words',
                cases=results,frozen_FWD_cell_checks=frozen_cells,two_step_boundary_truth_rows=32,
                unchanged_rule90_control=controls,
                scope='Excludes these two drive0011 full-binary return covers; no R1 proof, no R1 kill, no exclusion of constrained aperiodic observation languages.')
    (HERE/'sampled-return-cone-independent-check.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
