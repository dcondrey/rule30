"""Persist exact frozen CNFs and independently checked, trimmed boundary proofs."""
from __future__ import annotations
import argparse
import ctypes
import hashlib
import json
import subprocess
import time
from pathlib import Path
from diagnostic import HERE, query, cone_cnf, repeat
from pysat.solvers import Solver


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--checker',type=Path,required=True)
    parser.add_argument('--only-k',type=int,nargs='+')
    args=parser.parse_args()
    checker=args.checker.resolve()
    version=subprocess.check_output(['git','-C',str(checker.parent),'rev-parse','HEAD'],text=True).strip()
    out=json.loads((HERE/'diagnostic-results.json').read_text())
    directory=HERE/'certificates'
    directory.mkdir(exist_ok=True)
    for record in out['rows']:
        k=record['k']
        if 'n' not in record or (args.only_k is not None and k not in args.only_k): continue
        cert_path=HERE/f'certificate-k{k}.json'
        if cert_path.exists(): continue
        word=repeat(record['rho'],record['n'])
        cnf=directory/f'k{k}.cnf'
        raw=directory/f'k{k}.drup'
        trimmed=directory/f'k{k}-trimmed.drup'
        variables,clauses=cone_cnf(word)
        exact=f'p cnf {variables} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)
        if cnf.exists(): assert cnf.read_text()==exact
        else: cnf.write_text(exact)
        producer='CaDiCaL195' if k==2 else 'Glucose3'
        if not raw.exists():
            if k==2:
                with Solver(name='cadical195',bootstrap_with=clauses,with_proof=True) as solver:
                    assert not solver.solve()
                    # PySAT's seek/read does not flush CaDiCaL's C FILE buffer
                    # on this platform. Without fflush, the export is truncated.
                    assert ctypes.CDLL(None).fflush(None)==0
                    proof=solver.get_proof()
                assert proof and proof[-1].strip()=='0'
            else:
                result,again,proof=query(word,300,True)
                assert result['sat'] is False and again==clauses
            raw.write_text('\n'.join(proof)+'\n')
        log=HERE/f'drat-trim-k{k}.log'
        with log.open('w') as stream:
            p=subprocess.run([str(checker),str(cnf),str(raw),'-l',str(trimmed)],stdout=stream,stderr=subprocess.STDOUT)
        assert p.returncode==0 and 's VERIFIED' in log.read_text(), log
        # The artifact used by subsequent verification is the trimmed proof.
        checked=subprocess.run([str(checker),str(cnf),str(trimmed)],capture_output=True,text=True)
        assert checked.returncode==0 and 's VERIFIED' in checked.stdout
        (HERE/f'drat-trim-k{k}-trimmed.log').write_text(checked.stdout+checked.stderr)
        certificate=dict(k=k,n=record['n'],variables=variables,clauses=len(clauses),
                         producer=producer,checker='drat-trim',checker_commit=version,
                         checked=True,trimmed_proof_rechecked=True,
                         files={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (cnf,trimmed)})
        cert_path.write_text(json.dumps(certificate,indent=2)+'\n')
        print(json.dumps(certificate),flush=True)

if __name__=='__main__': main()
