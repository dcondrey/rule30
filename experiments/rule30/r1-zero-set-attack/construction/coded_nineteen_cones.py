"""Concrete 19-sample return-code candidates against frozen Rule30 cones."""
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
from threading import Timer
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'r1-isolated-column'))
from drat_trim import drat_trim

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'terminal-period'))
from factor_cone_check import cone_cnf,numeric_rho,Glucose3

CODES={'A':'0010000101010101010','B':'1000100001010101010'}
assert set(map(len,CODES.values()))=={19}


def solve(word,proof=False,seconds=60):
    variables,clauses=cone_cnf(word)
    started=time.monotonic()
    with Glucose3(bootstrap_with=clauses,with_proof=proof) as solver:
        timer=Timer(seconds,solver.interrupt);timer.start()
        try:sat=solver.solve_limited(expect_interrupt=True)
        finally:timer.cancel()
        record=dict(word=word,samples=len(word),initial_cells=2*len(word)-1,
                    variables=variables,clauses=len(clauses),sat=sat,seconds=time.monotonic()-started)
        if sat:
            model=set(solver.get_model())
            initial=''.join(str(int(i in model)) for i in range(1,2*len(word)))
            seed=sum(int(b)<<i for i,b in enumerate(initial))
            assert numeric_rho(seed,len(word))==word
            record.update(initial_right_row=initial,frozen_numeric_rho_verified=True)
        if sat is False and proof:return record,clauses,solver.get_proof()
    return record


def certify(label,word):
    lo,hi=0,len(word);queries=[]
    while hi-lo>1:
        mid=(lo+hi)//2;record=solve(word[:mid]);queries.append(record)
        assert record['sat'] is not None
        if record['sat']:lo=mid
        else:hi=mid
    record,clauses,proof=solve(word[:hi],True)
    base=HERE/f'coded19-{label}-n{hi}'
    cnf,drup,log=[base.with_suffix(ext) for ext in ('.cnf','.drup','.log')]
    cnf.write_text(f'p cnf {record["variables"]} {len(clauses)}\n'+
                   ''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
    drup.write_text('\n'.join(proof)+'\n')
    checked=subprocess.run([drat_trim(),str(cnf),str(drup)],
                           capture_output=True,text=True,timeout=60)
    log.write_text(checked.stdout+checked.stderr)
    assert checked.returncode==0 and 's VERIFIED' in checked.stdout
    predecessor=solve(word[:lo]) if lo else None
    return dict(shortest_prefix=hi,forbidden_prefix=word[:hi],predecessor=predecessor,
                queries=queries,certificate=record,proof_verified=True,
                files={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in (cnf,drup,log)})


def main():
    records=[]
    for length in (1,2):
        for letters in itertools.product('AB',repeat=length):
            code=''.join(letters);word=''.join(CODES[c] for c in code)
            record=solve(word);record['code']=code;records.append(record)
            print(json.dumps({k:v for k,v in record.items() if k not in ('initial_right_row','word')}),flush=True)
    failures=[record for record in records if record['sat'] is False]
    if not failures and all(record['sat'] for record in records):
        for code in ('AAA','AAB','ABA','ABB','BAA','BAB','BBA','BBB'):
            record=solve(''.join(CODES[c] for c in code));record['code']=code;records.append(record)
            print(json.dumps({k:v for k,v in record.items() if k not in ('initial_right_row','word')}),flush=True)
        failures=[record for record in records if record['sat'] is False]
    certificates=[]
    if failures:
        for first in failures[:2]:certificates.append(dict(code=first['code'],**certify(first['code'],first['word'])))
    report=dict(evidence='C specified finite-code cones only',codes=CODES,records=records,certificates=certificates,
                scope='Finite SAT is not an infinite lift; any refuted concatenation kills arbitrary concatenation of these two codes.')
    (HERE/'coded-nineteen-cones.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps([dict(code=c['code'],shortest_prefix=c['shortest_prefix']) for c in certificates]),flush=True)


if __name__=='__main__':main()
