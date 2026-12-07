# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""Registered depth-nine affine cube query on actual driven-right masks."""
from functools import reduce
from pathlib import Path
import json
import z3
from mask_cubic import replay, read_bits


def xor(values):
    return reduce(z3.Xor,values,z3.BoolVal(False))


def cone(center,label):
    k=len(center)-1
    seed=[z3.Bool(f'{label}_p{j}') for j in range(k)]
    row=seed[:]
    mask=[]
    for t in range(k):
        mask.append(z3.And(z3.Not(center[t]),row[0]))
        if t<k-1:
            row=[z3.Xor(center[t] if j==0 else row[j-1],z3.Or(row[j],row[j+1]))
                 for j in range(len(row)-1)]
    columns=[center,[xor([center[t],center[t+1],mask[t]]) for t in range(k)]]
    while len(columns[-1])>1:
        a,b=columns[-1],columns[-2]
        columns.append([z3.Xor(a[t+1],z3.Or(a[t],b[t])) for t in range(len(a)-1)])
    return seed,mask,columns[-1][0]


def run():
    k=9
    center=[z3.Bool(f'C{t}') for t in range(k+1)]
    cones=[cone(center,f'corner{s}') for s in range(8)]
    solver=z3.Solver()
    solver.set(timeout=60000)
    for s in (3,5,6,7):
        for t in range(k):
            solver.add(cones[s][1][t] == xor([cones[0][1][t]]+
                [z3.Xor(cones[0][1][t],cones[1<<j][1][t]) for j in range(3) if s&(1<<j)]))
    solver.add(xor([value for _,_,value in cones]))
    status=solver.check()
    out=dict(depth=k,status=str(status),solver_seconds_limit=60,z3_version=z3.get_version_string(),
        seed_or_center_enumerations=0,
        scope='A SAT cube refutes degree two on actual local masks; UNSAT excludes only this witness class.')
    if status==z3.sat:
        model=solver.model()
        c=read_bits(model,center)
        out['witnesses']=[dict(corner=s,**replay(c,read_bits(model,p),read_bits(model,z)))
                          for s,(p,z,_) in enumerate(cones)]
        masks=[list(map(int,w['mask'])) for w in out['witnesses']]
        assert len({tuple(z) for z in masks})==8
        for i in range(k):
            assert sum(z[i] for z in masks)%2==0
            for j in range(i+1,k):
                assert sum(z[i]*z[j] for z in masks)%2==0
        assert sum(w['value'] for w in out['witnesses'])%2==1
        out['degree_two_refuted']=True
    else:
        out['degree_two_refuted']=False
        if status==z3.unknown:
            out['reason_unknown']=solver.reason_unknown()
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    run()
