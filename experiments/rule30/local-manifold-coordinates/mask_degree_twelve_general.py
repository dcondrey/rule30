# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""One registered general affine four-cube query at depth twelve."""
from itertools import combinations
from pathlib import Path
import argparse
import json
import z3
from mask_cubic import replay,read_bits
from mask_degree_nine_cube import cone,xor


def canonical_constraints(masks):
    k=len(masks[0])
    dimension=(len(masks)-1).bit_length()
    assert len(masks)==1<<dimension
    directions=[[z3.Xor(masks[0][t],masks[1<<j][t]) for t in range(k)]
                for j in range(dimension)]
    pivots=[z3.Int(f'pivot{j}') for j in range(dimension)]
    constraints=[z3.And(0<=p,p<k) for p in pivots]
    constraints += [pivots[j]<pivots[j+1] for j in range(dimension-1)]
    for j in range(dimension):
        for t in range(k):
            constraints.append(z3.Implies(t<pivots[j],z3.Not(directions[j][t])))
            constraints.append(z3.Implies(t==pivots[j],directions[j][t]))
            constraints.append(z3.Implies(t==pivots[j],z3.Not(masks[0][t])))
            for other in range(dimension):
                if other!=j:
                    constraints.append(z3.Implies(t==pivots[other],z3.Not(directions[j][t])))
    return constraints


def run(timeout_ms=60000, output=None, canonical=False):
    k=12
    center=[z3.Bool(f'C{t}') for t in range(k+1)]
    cones=[cone(center,f'corner{s}') for s in range(16)]
    solver=z3.Solver()
    solver.set(timeout=timeout_ms)
    for s in range(1,16):
        if s&(s-1)==0:
            continue
        for t in range(k):
            solver.add(cones[s][1][t] == xor([cones[0][1][t]]+
                [z3.Xor(cones[0][1][t],cones[1<<j][1][t]) for j in range(4) if s&(1<<j)]))
    if canonical:
        # Unique row-reduced basis for the mask direction space, and the
        # unique affine origin having zero coordinates at every pivot.
        solver.add(*canonical_constraints([z for _,z,_ in cones]))
    solver.add(xor([value for _,_,value in cones]))
    status=solver.check()
    out=dict(depth=k,status=str(status),solver_seconds_limit=timeout_ms/1000,
             z3_version=z3.get_version_string(),seed_or_center_censuses=0,
             canonical_cube_labeling=canonical,
             scope='A SAT affine four-cube with odd parity certifies an essential quartic. Otherwise no general degree bound follows.')
    if status==z3.sat:
        model=solver.model()
        c=read_bits(model,center)
        out['witnesses']=[dict(corner=s,**replay(c,read_bits(model,p),read_bits(model,z)))
                          for s,(p,z,_) in enumerate(cones)]
        masks=[list(map(int,w['mask'])) for w in out['witnesses']]
        assert len({tuple(z) for z in masks})==16
        checks=0
        for degree in range(4):
            for indices in combinations(range(k),degree):
                assert sum(all(z[i] for i in indices) for z in masks)%2==0
                checks+=1
        assert sum(w['value'] for w in out['witnesses'])%2==1
        out['quartic_certified']=True
        out['degree_at_most_three_feature_parities_checked']=checks
    else:
        out['quartic_certified']=False
        if status==z3.unknown:
            out['reason_unknown']=solver.reason_unknown()
    target=Path(output) if output else Path(__file__).with_suffix('.json')
    target.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--timeout-ms',type=int,default=60000)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--canonical',action='store_true')
    args=parser.parse_args()
    assert args.timeout_ms>0
    run(args.timeout_ms,args.output,args.canonical)
