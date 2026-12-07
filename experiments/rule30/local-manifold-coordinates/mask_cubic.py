# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""Single-coefficient extraction and registered mask realizability queries."""
from __future__ import annotations
from functools import reduce
from itertools import product
from pathlib import Path
import hashlib
import json
import z3
from mask_affinity import reconstruct, scalar_row, word

BASE=Path(__file__).resolve().parent


def parse_polynomial(text):
    return {frozenset(term.split('*')) for term in text.split(' + ')}


def coefficient():
    path=BASE/'mask_phase_symbolic.json'
    saved=json.loads(path.read_text())
    polys={r['depth']:parse_polynomial(r['reduced_polynomial']) for r in saved['results']}
    assert {m for m in polys[7] if 'Z6' in m}=={frozenset({'Z6'})}
    assert max(sum(v.startswith('Z') for v in m) for m in polys[6])==2
    coeff={frozenset(v for v in m if v.startswith('C')) for m in polys[6]
           if {v for v in m if v.startswith('Z')}=={'Z0','Z3'}}
    assert coeff=={frozenset({'C2'})}
    return dict(mask_indices=[0,3,6],formal_coefficient='C2',
                actual_mask_remainder_coefficient='C1*C2*C4',
                saved_source=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                full_depth_eight_expansion=False)


def xor(bits):
    return reduce(z3.Xor,bits,z3.BoolVal(False))


def right_cone(center, prefix):
    k=len(center)-1
    seed=[z3.Bool(f'{prefix}_{j}') for j in range(k)]
    row=seed[:]
    masks=[]
    for t in range(k):
        masks.append(z3.And(not center[t],row[0]))
        if t<k-1:
            row=[z3.Xor(z3.BoolVal(bool(center[t])) if j==0 else row[j-1],
                        z3.Or(row[j],row[j+1])) for j in range(len(row)-1)]
    columns=[[z3.BoolVal(bool(c)) for c in center],
             [xor([z3.BoolVal(bool(center[t])),z3.BoolVal(bool(center[t+1])),masks[t]])
              for t in range(k)]]
    while len(columns[-1])>1:
        a,b=columns[-1],columns[-2]
        columns.append([z3.Xor(a[t+1],z3.Or(a[t],b[t])) for t in range(len(a)-1)])
    return seed,masks,columns[-1][0]


def read_bits(model, variables):
    return [int(z3.is_true(model.eval(v,model_completion=True))) for v in variables]


def replay(center, seed, mask):
    k=len(center)-1
    left=reconstruct(center,mask)
    initial=({0} if center[0] else set()) | {-j for j,b in enumerate(left,1) if b} | {j for j,b in enumerate(seed,1) if b}
    row=initial
    got_c=[]
    got_z=[]
    for t in range(k+1):
        got_c.append(int(0 in row))
        if t<k:
            got_z.append(int(0 not in row and 1 in row))
            row=scalar_row(row)
    assert got_c==center and got_z==mask
    return dict(center=word(center),mask=word(mask),right_seed=word(seed),
                initial_left=word(left),initial_ones=sorted(initial),value=left[-1],
                scalar_rule30_replay=True)


def cube():
    center=list(map(int,'011011000'))
    corners=[]
    parity=0
    for a,b,c in product((0,1),repeat=3):
        mask=[a,0,0,b,0,0,c,1]
        seed,z,value=right_cone(center,f'cube_{a}{b}{c}')
        solver=z3.Solver()
        solver.set(timeout=30000)
        solver.add(*[v==bool(bit) for v,bit in zip(z,mask)])
        result=solver.check()
        if result==z3.sat:
            model=solver.model()
            witness=replay(center,read_bits(model,seed),mask)
            assert witness['value']==read_bits(model,[value])[0]
            parity^=witness['value']
            corners.append(dict(parameters=[a,b,c],status='sat',**witness))
        else:
            corners.append(dict(parameters=[a,b,c],status=str(result),mask=word(mask)))
    all_realized=all(c['status']=='sat' for c in corners)
    return dict(center=word(center),corners=corners,all_corners_realized=all_realized,
                output_xor=parity if all_realized else None,
                degree_two_refuted=all_realized and parity==1)


def no11_affinity():
    center=list(map(int,'0100000'))
    cones=[right_cone(center,f'no11_{i}') for i in range(4)]
    solver=z3.Solver()
    solver.set(timeout=30000)
    for t in range(len(center)-1):
        solver.add(z3.Not(xor([z[t] for _,z,_ in cones])))
    solver.add(xor([v for _,_,v in cones]))
    result=solver.check()
    out=dict(center=word(center),status=str(result))
    if result==z3.sat:
        model=solver.model()
        out['witnesses']=[replay(center,read_bits(model,p),read_bits(model,z)) for p,z,_ in cones]
        assert all(sum(int(w['mask'][t]) for w in out['witnesses'])%2==0 for t in range(len(center)-1))
        assert sum(w['value'] for w in out['witnesses'])%2==1
        out['affine_refuted']=True
    else:
        out['affine_refuted']=False
        out['scope']='No general conclusion; this single existential query has no replayable witness.'
    return out


if __name__=='__main__':
    out=dict(coefficient=coefficient(),cube=cube(),no11=no11_affinity(),
             seed_or_center_censuses=0,z3_version=z3.get_version_string(),
             scope='Exact finite-cone witnesses where SAT; no infinite common finite-row center trace asserted.')
    BASE.joinpath('mask_cubic.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))
