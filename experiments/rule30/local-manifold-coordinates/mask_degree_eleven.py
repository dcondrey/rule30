# /// script
# requires-python = ">=3.11"
# dependencies = ["z3-solver"]
# ///
"""Extract one retained coefficient and check a new uniform quartic removal."""
from functools import reduce
from pathlib import Path
import hashlib
import json
import z3
import mask_affinity as anf
from mask_degree_nine import parse,groups

BASE=Path(__file__).resolve().parent


def add(*polys):
    return anf.add(*polys)


def mul(*polys):
    return reduce(anf.mul,polys,{0})


def replacement(t):
    c=lambda j:anf.cv(t+j)
    z=lambda j:anf.zv(t+j)
    h=mul(add({0},c(4)),add({0},c(5)))
    d=mul(add({0},c(6)),c(5))
    p=mul(c(1),c(2),c(4))
    return add(mul(c(1),c(2),h,add({0},c(6)),z(0),z(3)),
               mul(p,add({0},c(3)),add(mul(z(0),z(6)),mul(d,z(0)),mul(d,z(0),z(3)))))


def xor(items):
    return reduce(z3.Xor,items,z3.BoolVal(False))


def expression(p,centers,masks):
    terms=[]
    for m in sorted(p):
        factors=[centers[i] for i in range(len(centers)) if m&(1<<i)]
        factors += [masks[i] for i in range(len(masks)) if m&(1<<(anf.NV+i))]
        assert not m>> (anf.NV+len(masks))
        terms.append(z3.And(*factors))
    return xor(terms)


def run():
    source=BASE/'mask_degree_nine.json'
    saved=json.loads(source.read_text())
    p9=parse(saved['raw_expansions']['9']['reduced_polynomial'])
    k=groups(p9)[(0,3,6)]
    expected=parse('C1 + C2 + C1*C2 + C1*C4 + C1*C2*C4 + C1*C5 + C2*C4*C5')
    assert k==expected
    u=parse('1 + C1 + C1*C4 + C4*C5')
    h=parse('1 + C4 + C5 + C4*C5')
    decomposition=add(mul(anf.cv(2),u),parse('C1*C4*C5'),mul(anf.cv(1),h))
    assert decomposition==k
    lhs=mul(k,parse('Z0*Z3*Z6*Z9'))
    rhs=add(mul(u,anf.zv(9),replacement(0)),
            mul(parse('C1*C4*Z0'),replacement(3)),
            mul(parse('C1*Z0*Z3*Z9'),h,parse('1 + C6')))
    degree=max(map(len,groups(rhs)))
    assert degree<=3
    centers=[z3.Bool(f'C{i}') for i in range(10)]
    row=[z3.Bool(f'P{i}') for i in range(10)]
    masks=[]
    for t in range(10):
        masks.append(z3.And(z3.Not(centers[t]),row[0]))
        if t<9:
            row=[z3.Xor(centers[t] if i==0 else row[i-1],z3.Or(row[i],row[i+1]))
                 for i in range(len(row)-1)]
    solver=z3.Solver()
    solver.set(timeout=30000)
    solver.add(z3.Xor(expression(lhs,centers,masks),expression(rhs,centers,masks)))
    status=solver.check()
    assert status==z3.unsat,status
    result=dict(saved_source=source.name,saved_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        candidate_quartic_support=[0,3,6,9],coefficient=anf.polynomial_text(k),
        coefficient_decomposition_verified=True,replacement_mask_degree=degree,
        replacement_polynomial=anf.polynomial_text(rhs),
        new_universal_cone_check=str(status),free_center_bits=10,free_right_seed_bits=10,
        z3_version=z3.get_version_string(),seed_or_center_enumerations=0,
        full_depth_ten_or_eleven_expansions=0,retained_tests_repeated=0,
        actual_mask_degree_bound_at_eleven=3,first_essential_quartic_lower_bound=12,
        scope='Written uniform algebraic proof using retained compatibility identities; one new SMT cross-check, no exported solver proof. No assertion of a quartic at twelve or transfer to PSI/BWH+.')
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='replacement_polynomial'},indent=2))


if __name__=='__main__':
    run()
