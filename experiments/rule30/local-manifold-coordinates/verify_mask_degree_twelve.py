"""Independent four-variable Boolean-ring check of the selected cube formulas."""
from pathlib import Path
import hashlib
import json

BASE=Path(__file__).resolve().parent


def add(*polys):
    out=set()
    for p in polys:
        out.symmetric_difference_update(p)
    return out


def mul(p,q):
    out=set()
    for a in p:
        for b in q:
            out.symmetric_difference_update({a|b})
    return out


def constant(value):
    return {0} if value else set()


def evaluate(p,assignment):
    return sum((m&assignment)==m for m in p)%2


def run():
    path=BASE/'mask_degree_twelve_cube.json'
    data=json.loads(path.read_text())
    center=[constant(int(c)) for c in data['center']]
    a,b,c,d=({1<<i} for i in range(4))
    zero=set()
    z=[a,zero,zero,b,{0},zero,zero,c,zero,zero,d,zero]
    columns=[center,[add(center[t+1],center[t],z[t]) for t in range(12)]]
    while len(columns[-1])>1:
        left,right=columns[-1],columns[-2]
        columns.append([add(left[t+1],left[t],right[t],mul(left[t],right[t]))
                        for t in range(len(left)-1)])
    formal=columns[-1][0]
    assert formal=={8,10,15} # d + bd + abcd
    constraint=mul(mul(add({0},b),add({0},c)),d)
    cubic=add(formal,mul(a,constraint))
    assert cubic=={8,10,9,11,13} # d + bd + ad + abd + acd
    sat=0
    for corner in data['corners']:
        assignment=sum(v<<j for j,v in enumerate(corner['parameters']))
        assert evaluate(formal,assignment)==corner['formal_value']
        if corner['status']=='sat':
            sat+=1
            assert corner['scalar_rule30_replay']
            assert evaluate(constraint,assignment)==0
            assert evaluate(cubic,assignment)==corner['value']
        else:
            assert corner['status']=='unsat'
            assert evaluate(constraint,assignment)==1
    assert sat==14
    out=dict(saved_cube_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        symbolic_inverse_reconstruction='d + bd + abcd',
        actual_family_constraint='(1+b)(1+c)d=0',
        cubic_replacement='d + bd + ad + abd + acd',
        four_variable_polynomial_identities_verified=True,realizable_corners_checked=14,
        repeated_solver_queries=0,
        scope='Checks the selected-family algebra. Impossibility is proved by the written boundary argument; no general degree bound at twelve follows.')
    BASE.joinpath('mask_degree_twelve_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    run()
