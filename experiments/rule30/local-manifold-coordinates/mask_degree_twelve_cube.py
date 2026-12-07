# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""The registered specified depth-twelve cube, with independent row replays."""
from itertools import product
from pathlib import Path
import json
import z3
from mask_affinity import reconstruct
from mask_cubic import right_cone,read_bits,replay


def run():
    center=list(map(int,'0110010010010'))
    corners=[]
    formal_parity=0
    for parameters in product((0,1),repeat=4):
        a,b,c,d=parameters
        mask=[a,0,0,b,1,0,0,c,0,0,d,0]
        value=reconstruct(center,mask)[-1]
        formal_parity^=value
        seed,z,output=right_cone(center,'corner'+''.join(map(str,parameters)))
        solver=z3.Solver()
        solver.set(timeout=30000)
        solver.add(*[bit==bool(wanted) for bit,wanted in zip(z,mask)])
        result=solver.check()
        corner=dict(parameters=list(parameters),mask=''.join(map(str,mask)),
                    formal_value=value,status=str(result))
        if result==z3.sat:
            model=solver.model()
            corner.update(replay(center,read_bits(model,seed),mask))
            assert corner['value']==read_bits(model,[output])[0]==value
        elif result==z3.unknown:
            corner['reason_unknown']=solver.reason_unknown()
        corners.append(corner)
    all_realized=all(c['status']=='sat' for c in corners)
    values={tuple(c['parameters']):c['formal_value'] for c in corners}
    coefficients=[]
    for selected in range(16):
        coefficient=0
        for assignment in range(16):
            if assignment & ~selected == 0:
                coefficient ^= values[tuple((assignment>>j)&1 for j in range(4))]
        if coefficient:
            coefficients.append(''.join('abcd'[j] for j in range(4) if selected&(1<<j)) or '1')
    out=dict(depth=12,center=''.join(map(str,center)),cube='(a,0,0,b,1,0,0,c,0,0,d,0)',
        formal_polynomial=' + '.join(coefficients) or '0',formal_cube_parity=formal_parity,
        all_corners_realized=all_realized,realized_corners=sum(c['status']=='sat' for c in corners),
        actual_cube_parity=formal_parity if all_realized else None,
        quartic_certified=all_realized and formal_parity==1,corners=corners,
        z3_version=z3.get_version_string(),seed_or_center_censuses=0,retained_tests_repeated=0,
        scope='One specified cube. A noncertificate gives no uniform degree bound at twelve and no all-degree delay conclusion.')
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='corners'},indent=2))
    print([(c['parameters'],c['status'],c['formal_value']) for c in corners])


if __name__=='__main__':
    run()
