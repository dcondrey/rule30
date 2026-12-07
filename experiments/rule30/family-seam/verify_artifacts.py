"""Read-only recheck of every persisted proof, predecessor, and frozen source."""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from diagnostic import HERE, cone_cnf, numeric_rho, repeat, rule90_control


def digest(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--checker',type=Path,required=True)
    args=parser.parse_args()
    repo=HERE.parents[2]
    sources=json.loads((HERE/'frozen-sha256.json').read_text())
    for relative,wanted in sources.items(): assert digest(repo/relative)==wanted,relative
    controls=rule90_control(6)
    assert all(r['L90_bijective'] and r['torus_ok'] for r in controls)
    data=json.loads((HERE/'diagnostic-results.json').read_text())
    assert [r['k'] for r in data['rows']]==list(range(11))
    rows=[]
    work=[(r,json.loads((HERE/f"certificate-k{r['k']}.json").read_text())) for r in data['rows']]
    uniform=json.loads((HERE/'uniform-seam-certificate.json').read_text())
    work.append((dict(k='uniform',forbidden_prefix=uniform['word'],n=uniform['n']),uniform))
    for record,cert in work:
        k=record['k']
        assert record['n']==cert['n']
        if k!='uniform':
            expected='00001'*2+'001'*(k+2)
            assert record['rho']==expected and record['h']==16+3*k
            assert record['forbidden_prefix']==repeat(expected,record['n'])
            initial=record['predecessor']['initial_row']
            assert len(initial)==2*(record['n']-1)-1
            seed=sum(int(b)<<j for j,b in enumerate(initial))
            assert numeric_rho(seed,record['n']-1)==record['forbidden_prefix'][:-1]
        for relative,wanted in cert['files'].items(): assert digest(HERE/relative)==wanted,relative
        cnf=next(HERE/p for p in cert['files'] if p.endswith('.cnf'))
        proof=next(HERE/p for p in cert['files'] if p.endswith('.drup'))
        variables,clauses=cone_cnf(record['forbidden_prefix'])
        expected=f'p cnf {variables} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses)
        assert cnf.read_text()==expected,cnf
        checked=subprocess.run([str(args.checker.resolve()),str(cnf),str(proof)],capture_output=True,text=True)
        assert checked.returncode==0 and 's VERIFIED' in checked.stdout,(k,checked.stdout,checked.stderr)
        rows.append(dict(k=k,n=record['n'],exact_frozen_cnf=True,proof_checked=True,
                         numeric_predecessor_verified=k!='uniform'))
        print(json.dumps(rows[-1]),flush=True)
    out=dict(frozen_sources_unchanged=len(sources),rule90_control=controls,rows=rows)
    (HERE/'artifact-verification.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__': main()
