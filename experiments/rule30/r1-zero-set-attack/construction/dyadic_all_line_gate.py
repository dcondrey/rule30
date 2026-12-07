"""All-two-sided-preimage form of the uniform q14/T4 reset obstruction."""
from __future__ import annotations
import json
from pathlib import Path
from dyadic_preimage_gate import all_line_preimages,step

HERE=Path(__file__).resolve().parent


def main():
    records=[];q=14
    for b3 in range(1<<q):
        b0=step(b3,q);b1=step(b0,q);b2=step(b1,q)
        if step(b2,q)!=b3 or b3&1:continue
        clock=[b&1 for b in(b0,b1,b2,b3)]
        frontier={(b0,q)};layers=[]
        for d in range(8):
            new=set()
            considered=[]
            for target,width in sorted(frontier):
                for source,period in all_line_preimages(target,width):
                    centre_ok=(source&1)==clock[(3-d)%4]
                    neighbour_ok=d>0 or ((source>>1)&1)!=((b3>>1)&1)
                    considered.append(dict(target=target,target_period=width,preimage=source,preimage_period=period,
                        centre_ok=centre_ok,neighbour_ok=neighbour_ok))
                    if centre_ok and neighbour_ok:new.add((source,period))
            frontier=new
            layers.append(dict(backward_distance=d,reachable_rows=len(frontier),rows=sorted(frontier),all_preimages_considered=considered))
            if not frontier:break
        records.append(dict(background_phases=[b0,b1,b2,b3],clock=''.join(map(str,clock)),extinct=not frontier,layers=layers))
    result=dict(evidence='C',all_two_sided_preimages=True,q=q,T=4,backgrounds=len(records),all_extinct=all(r['extinct'] for r in records),records=records)
    output=HERE/'dyadic-all-line-gate-T4-q14.json'
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='records'}))


if __name__=='__main__':main()
