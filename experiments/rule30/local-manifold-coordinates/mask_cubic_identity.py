# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""Check the new uniform cubic-removal identity as a Boolean cone identity."""
from functools import reduce
from pathlib import Path
import json
import z3


def xor(*items):
    return reduce(z3.Xor,items,z3.BoolVal(False))


c=[z3.Bool(f'C{t}') for t in range(7)]
row=[z3.Bool(f'R{j}') for j in range(1,8)]
z=[]
for t in range(7):
    z.append(z3.And(z3.Not(c[t]),row[0]))
    if t<6:
        row=[z3.Xor(c[t] if j==0 else row[j-1],z3.Or(row[j],row[j+1]))
             for j in range(len(row)-1)]
a,b,d=z[0],z[3],z[6]
h=z3.And(z3.Not(c[4]),z3.Not(c[5]))
q=z3.And(c[5],z3.Not(c[6]))
lock=z3.And(c[1],c[2],c[4],z3.Not(c[3]),a,z3.Not(b),xor(d,q))
left=z3.And(c[2],a,b,d)
right=z3.And(c[1],c[2],xor(
    z3.And(h,z3.Not(c[6]),a,b),
    z3.And(c[4],z3.Not(c[3]),xor(z3.And(a,d),z3.And(q,a),z3.And(q,a,b)))))
checks={}
for name,violation in [('locked_branch',lock),('full_cubic_to_quadratic',xor(left,right))]:
    solver=z3.Solver()
    solver.set(timeout=30000)
    solver.add(violation)
    result=solver.check()
    assert result==z3.unsat,(name,result)
    checks[name]=str(result)
out=dict(checks=checks,free_center_bits=7,free_right_bits=7,
         seed_or_center_enumerations=0,z3_version=z3.get_version_string(),
         scope='SMT cross-check of a written uniform local proof; no exported solver certificate or proof-assistant verification claimed.')
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
