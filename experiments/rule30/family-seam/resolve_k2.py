"""Resolve the diagnostic's timed-out k=2 with an incremental CaDiCaL cone."""
from __future__ import annotations
import json
import time
from diagnostic import HERE, cone_cnf, numeric_rho, repeat
from pysat.solvers import Solver


def main():
    rho='00001'*2+'001'*4
    maximum=200
    variables,clauses=cone_cnf(repeat(rho,maximum))
    units=[c[0] for c in clauses if len(c)==1]
    base=[c for c in clauses if len(c)>1]
    assert len(units)==maximum
    cache={}
    with Solver(name='cadical195',bootstrap_with=base) as solver:
        def feasible(n):
            if n not in cache:
                t=time.monotonic()
                sat=solver.solve(assumptions=units[:n])
                result=dict(n=n,sat=sat,seconds=time.monotonic()-t,
                            solver='cadical195',transition_cone_samples=maximum)
                if sat:
                    model=set(solver.get_model())
                    initial=''.join(str(int(i in model)) for i in range(1,2*n))
                    assert numeric_rho(sum(int(b)<<i for i,b in enumerate(initial)),n)==repeat(rho,n)
                    result.update(initial_row=initial,numeric_rho_verified=True)
                cache[n]=result
                print(json.dumps({a:b for a,b in result.items() if a!='initial_row'}),flush=True)
            return cache[n]['sat']
        assert feasible(160)
        assert not feasible(200)
        lo,hi=160,200
        while hi-lo>1:
            mid=(hi+lo)//2
            if feasible(mid): lo=mid
            else: hi=mid
    path=HERE/'diagnostic-results.json'
    out=json.loads(path.read_text())
    record=out['rows'][2]
    assert record['k']==2
    record['initial_attempt']={a:record.pop(a) for a in ('status','tested','last_query') if a in record}
    record.update(n=hi,predecessor=cache[lo],forbidden_prefix=repeat(rho,hi),
                  resolution_queries=[{a:b for a,b in r.items() if a!='initial_row'} for r in cache.values()])
    path.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(k=2,n=hi)),flush=True)

if __name__=='__main__': main()
