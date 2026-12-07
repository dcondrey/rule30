"""Canonical-prefix diagnostic using the unchanged terminal-period cone."""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from threading import Timer

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'terminal-period'))
from factor_cone_check import cone_cnf, Glucose3, numeric_rho, repeat, canonical, check_proof
from controls import rule90_control


def query(word, seconds=90, proof=False):
    start = time.monotonic()
    variables, clauses = cone_cnf(word)
    with Glucose3(bootstrap_with=clauses, with_proof=proof) as solver:
        timer = Timer(seconds, solver.interrupt)
        timer.start()
        try:
            sat = solver.solve_limited(expect_interrupt=True)
        finally:
            timer.cancel()
        result = dict(sat=sat, n=len(word), variables=variables,
                      clauses=len(clauses), seconds=time.monotonic()-start)
        if sat:
            model = set(solver.get_model())
            initial = ''.join(str(int(i in model)) for i in range(1, 2*len(word)))
            seed = sum(int(b) << i for i, b in enumerate(initial))
            assert numeric_rho(seed, len(word)) == word
            result.update(initial_row=initial, numeric_rho_verified=True)
        elif sat is False and proof:
            return result, clauses, solver.get_proof()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--max-k', type=int, default=10)
    parser.add_argument('--certify', action='store_true')
    parser.add_argument('--only-k', type=int, nargs='+')
    args = parser.parse_args()
    path = HERE / 'diagnostic-results.json'
    if args.certify:
        out = json.loads(path.read_text())
        directory = HERE / 'certificates'
        directory.mkdir(exist_ok=True)
        for record in out['rows']:
            if 'n' not in record or (args.only_k is not None and record['k'] not in args.only_k):
                continue
            cert_path=HERE/f"certificate-k{record['k']}.json"
            if cert_path.exists():
                continue
            word = repeat(record['rho'], record['n'])
            solved=query(word, 300, True)
            if not isinstance(solved,tuple):
                print(json.dumps(dict(k=record['k'],certificate_status='not_unsat',query=solved)),flush=True)
                continue
            result, clauses, proof = solved
            cnf = directory / f"k{record['k']}.cnf"
            drup = directory / f"k{record['k']}.drup"
            cnf.write_text(f"p cnf {result['variables']} {len(clauses)}\n" +
                           ''.join(' '.join(map(str,c))+' 0\n' for c in clauses))
            drup.write_text('\n'.join(proof)+'\n')
            checked = check_proof([canonical(c) for c in clauses], proof)
            assert checked['checked'] and checked['empty_seen']
            certificate = dict(k=record['k'],n=record['n'],variables=result['variables'], clauses=len(clauses),
                proof_check=checked, files={str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest()
                                           for p in (cnf, drup)})
            cert_path.write_text(json.dumps(certificate, indent=2)+'\n')
            print(json.dumps(certificate), flush=True)
        return
    assert not path.exists(), 'Preserve previous measurements; move explicitly before rerun'
    out = dict(evidence='M diagnostic, not an all-k proof', rows=[],
               rule90_control=rule90_control(6))
    for k in range(args.max_k+1):
        rho = '00001'*2 + '001'*(k+2)
        cap = 6*len(rho)+64
        record = dict(k=k, h=len(rho), rho=rho, queries=[])
        cache = {}
        def feasible(n):
            if n not in cache:
                cache[n] = query(repeat(rho,n))
                record['queries'].append({a:b for a,b in cache[n].items() if a!='initial_row'})
                print(json.dumps(dict(k=k, **record['queries'][-1])), flush=True)
            return cache[n]['sat']
        lo, hi = 0, min(51+6*k, cap)
        status = feasible(hi)
        while status is True and hi < cap:
            lo, hi = hi, min(2*hi,cap)
            status = feasible(hi)
        if status is False:
            while hi-lo > 1:
                mid = (lo+hi)//2
                status = feasible(mid)
                if status is None:
                    break
                if status:
                    lo=mid
                else:
                    hi=mid
            if hi-lo == 1:
                record.update(n=hi, predecessor=cache[lo], forbidden_prefix=repeat(rho,hi))
            else:
                record.update(status='timeout', sat_lower_bound=lo, unsat_upper_bound=hi)
        else:
            record.update(status='timeout' if status is None else 'cap_sat', tested=hi,
                          last_query=cache[hi])
        out['rows'].append(record)
        path.write_text(json.dumps(out, indent=2)+'\n')
        print(json.dumps({a:b for a,b in record.items() if a not in ('queries','predecessor','last_query')}),flush=True)

if __name__ == '__main__':
    main()
