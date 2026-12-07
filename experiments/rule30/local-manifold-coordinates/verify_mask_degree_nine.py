"""Replay the saved degree-nine certificate without repeating its solver query."""
from itertools import combinations,product
from pathlib import Path
import hashlib
import json
from mask_affinity import scalar_row, reconstruct, right_mask
from mask_degree_nine import parse, specialize, zero_run_reduce
import mask_affinity as anf

BASE=Path(__file__).resolve().parent
query=BASE/'mask_degree_nine_cube.json'
saved=json.loads(query.read_text())
assert saved['status']=='sat' and saved['degree_two_refuted']
by_corner={}
extended=[]
for witness in saved['witnesses']:
    center=list(map(int,witness['center']))
    mask=list(map(int,witness['mask']))
    initial=set(witness['initial_ones'])
    row=initial.copy()
    for t in range(10):
        assert int(0 in row)==center[t]
        if t<9:
            assert int(0 not in row and 1 in row)==mask[t]
            row=scalar_row(row)
    a,b,c=mask[0],mask[3],mask[7]
    assert mask==[a,0,0,b,1,0,0,c,0]
    assert witness['value']==(b^c^(b&c)^(a&b&c))
    assert int(-9 in initial)==witness['value']
    by_corner[a,b,c]=witness['value']
    # Extend to one full prescribed center: C_t=1 for all t>=9.
    # Triangular coding changes only B9 when C9 is toggled.
    center[-1]=1
    initial.symmetric_difference_update({-9})
    row=initial.copy()
    for t in range(10):
        assert int(0 in row)==center[t]
        if t<9:
            assert int(0 not in row and 1 in row)==mask[t]
            row=scalar_row(row)
    assert int(-9 in initial)==1^witness['value']
    extended.append(dict(parameters=[a,b,c],mask_prefix=''.join(map(str,mask)),
                         right_seed=witness['right_seed'],initial_ones=sorted(initial),
                         value=1^witness['value']))
assert set(by_corner)==set(product((0,1),repeat=3))
assert sum(by_corner.values())%2==1
# Every feature of a quadratic formula has even parity on these masks.
masks=[list(map(int,w['mask'])) for w in saved['witnesses']]
for degree in (0,1,2):
    for indices in combinations(range(9),degree):
        assert sum(all(z[i] for i in indices) for z in masks)%2==0

data_path=BASE/'mask_degree_nine.json'
data=json.loads(data_path.read_text())
data['after_full_zero_run_reduction']={
    label:{str(k):anf.polynomial_text(zero_run_reduce(parse(
                (data['raw_expansions'][str(k)]['reduced_polynomial'] if k>=8 else
                 next(r['reduced_polynomial'] for r in json.loads((BASE/'mask_phase_symbolic.json').read_text())['results'] if r['depth']==k))),ones))
           for k in (6,7,8,9)}
    for label,ones in [('010_infinite',{1}),('0110110_zero_extended',{1,2,4,5})]}
data_path.write_text(json.dumps(data,indent=2)+'\n')
# Check the new expansions and the compatibility-replaced representation on
# the certificate, not by a second search or a repeated seed census.
for witness in saved['witnesses']:
    c=list(map(int,witness['center']))
    z=list(map(int,witness['mask']))
    left=reconstruct(c,z)
    for k in (8,9):
        for key in ('raw_expansions','after_depth_eight_compatibility'):
            p=parse(data[key][str(k)]['reduced_polynomial'])
            assert anf.evaluate(p,c,z)==left[k-1]

out=dict(saved_query_sha256=hashlib.sha256(query.read_bytes()).hexdigest(),
         scalar_rule30_replays=16,quadratic_feature_parities_verified=46,
         cube='Z=(a,0,0,b,1,0,0,c,0)',
         original_center_prefix='0110010010',original_output='b+c+bc+abc',
         full_driven_center='C_0...C_8=011001001; C_t=1 for every t>=9',
         full_driven_masks='the nine-bit cube masks followed by zeros forever',
         full_driven_output='1+b+c+bc+abc',
         witnesses=sorted(extended,key=lambda w:w['parameters']),
         scope='Finite full rows share ten center bits only. Complete prescribed-center driven masks share one infinite C; their reconstructed initial left halves need not be finite.')
BASE.joinpath('mask_degree_nine_certificate.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
print(json.dumps(data['after_full_zero_run_reduction'],indent=2))
