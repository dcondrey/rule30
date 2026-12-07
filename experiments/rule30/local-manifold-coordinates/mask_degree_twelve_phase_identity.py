# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""One new generic cone check of the gated missing-corner implication."""
from pathlib import Path
import json
import z3

center=[z3.Bool(f'C{i}') for i in range(8)]
row=[z3.Bool(f'P{i}') for i in range(8)]
masks=[]
for t in range(8):
    masks.append(z3.And(z3.Not(center[t]),row[0]))
    if t<7:
        row=[z3.Xor(center[t] if i==0 else row[i-1],z3.Or(row[i],row[i+1]))
             for i in range(len(row)-1)]
selector=z3.And(*[c==bool(want) for c,want in zip(center,map(int,'00100100'))])
violation=z3.And(selector,masks[1],z3.Not(masks[0]),z3.Not(masks[4]),masks[7])
solver=z3.Solver()
solver.set(timeout=30000)
solver.add(violation)
result=solver.check()
assert result==z3.unsat,result
out=dict(center_selector='00100100',implication='Z1=1 and Z0=Z4=0 imply Z7=0',
         generic_cone_check=str(result),free_center_bits=8,free_right_seed_bits=8,
         z3_version=z3.get_version_string(),retained_tests_repeated=0,
         scope='One new cross-check of a written uniform gated identity; no exported proof certificate and no uniform degree bound at twelve.')
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
