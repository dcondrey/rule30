# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""Check canonical cube labeling using saved witnesses, without an old search."""
from pathlib import Path
import json
import z3
from mask_degree_twelve_general import canonical_constraints

BASE=Path(__file__).resolve().parent


def canonicalize(masks):
    n=len(masks[0]); dimension=(len(masks)-1).bit_length()
    numbers=[sum(int(b)<<j for j,b in enumerate(z)) for z in masks]
    rows=[numbers[1<<j]^numbers[0] for j in range(dimension)]
    pivots=[]
    for col in range(n):
        i=len(pivots)
        if i==dimension: break
        source=next((j for j in range(i,dimension) if rows[j]&(1<<col)),None)
        if source is None: continue
        rows[i],rows[source]=rows[source],rows[i]
        for j in range(dimension):
            if j!=i and rows[j]&(1<<col): rows[j]^=rows[i]
        pivots.append(col)
    assert len(pivots)==dimension
    origin=numbers[0]
    for row,pivot in zip(rows,pivots):
        if origin&(1<<pivot): origin^=row
    result=[]
    for label in range(1<<dimension):
        v=origin
        for j,row in enumerate(rows):
            if label&(1<<j): v^=row
        result.append(''.join(str((v>>j)&1) for j in range(n)))
    assert set(result)==set(masks)
    return result


def check(masks):
    canonical=canonicalize(masks)
    solver=z3.Solver()
    solver.add(*canonical_constraints([[z3.BoolVal(c=='1') for c in z] for z in canonical]))
    status=solver.check()
    assert status==z3.sat,status
    return str(status)


saved=json.loads((BASE/'mask_degree_nine_cube.json').read_text())['witnesses']
assert [w['corner'] for w in saved]==list(range(8))
first=check([w['mask'] for w in saved])
assert sum(w['value'] for w in saved)%2==1
synthetic=[]
for label in range(16):
    mask=[0]*12
    mask[4]=1
    for j,t in enumerate((0,3,7,10)): mask[t]=(label>>j)&1
    synthetic.append(''.join(map(str,mask)))
second=check(synthetic)
out=dict(saved_essential_cubic_cube=first,synthetic_affine_four_cube=second,
         retained_searches_repeated=0,
         scope='Controls for the new canonical-label encoding; saved mask set is relabeled, not rediscovered by an old search. The synthetic control asserts cube geometry only, not Rule 30 realizability.')
BASE.joinpath('mask_cube_canonical_verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
