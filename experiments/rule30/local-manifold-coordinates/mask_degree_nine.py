"""New depth-eight/nine expansions, reusing the saved depth-six/seven inputs."""
from pathlib import Path
import hashlib
import json
import mask_affinity as anf

BASE = Path(__file__).resolve().parent
anf.NV = 12


def parse(text):
    out = set()
    for term in text.split(' + '):
        if term == '0':
            continue
        m = 0
        for factor in term.split('*'):
            if factor != '1':
                m |= 1 << (int(factor[1:]) + (anf.NV if factor[0] == 'Z' else 0))
        out ^= {m}
    return out


def shift(p, amount=1):
    return {m << amount for m in p}


def groups(p):
    out = {}
    for m in p:
        zs = tuple(i for i in range(anf.NV) if m & (1 << (anf.NV+i)))
        out.setdefault(zs, set()).add(m & ((1 << anf.NV)-1))
    return out


def specialize(p, ones):
    ones = sum(1 << j for j in ones)
    out = set()
    for m in p:
        cs = m & ((1 << anf.NV)-1)
        if cs & ones == cs:
            out ^= {m ^ cs}
    return out


def zero_run_reduce(p, ones):
    """For fixed C, discard pinned masks and keep the earliest per zero run."""
    out = set()
    for m in specialize(p,ones):
        zs=[i for i in range(anf.NV) if m & (1 << (anf.NV+i))]
        if set(zs) & set(ones):
            continue
        kept=[]
        for i in zs:
            if not kept or any(j in ones for j in range(kept[-1]+1,i)):
                kept.append(i)
        out ^= {sum(1 << (anf.NV+i) for i in kept)}
    return out


def step(a, b):
    return anf.reduce_poly(anf.add(shift(a), a, b, anf.mul(a, b)))


def describe(p):
    g = groups(p)
    return dict(monomial_count=len(p), maximum_mask_degree=max(map(len,g),default=0),
                nonlinear_coefficients=[dict(mask_indices=list(zs),coefficient=anf.polynomial_text(cs))
                    for zs,cs in sorted(g.items()) if len(zs)>1],
                reduced_polynomial=anf.polynomial_text(p))


def run():
    path = BASE/'mask_phase_symbolic.json'
    saved = json.loads(path.read_text())
    p = {r['depth']:parse(r['reduced_polynomial']) for r in saved['results']}
    p[8] = step(p[7],p[6])
    p[9] = step(p[8],p[7])
    g8 = groups(p[8])
    diff = anf.add(g8.get((0,6),set()),g8.get((3,6),set()))
    # Previously proved full replacement of C2*Z0*Z3*Z6 on actual masks.
    replacement = parse('C1*C2*Z0*Z3')
    replacement = anf.mul(replacement, parse('1 + C4'))
    replacement = anf.mul(replacement, parse('1 + C5'))
    replacement = anf.mul(replacement, parse('1 + C6'))
    part = parse('Z0*Z6 + C5*Z0 + C5*C6*Z0 + C5*Z0*Z3 + C5*C6*Z0*Z3')
    part = anf.mul(part, parse('C1*C2*C4 + C1*C2*C3*C4'))
    q8 = anf.reduce_poly(anf.add(p[8],parse('C2*Z0*Z3*Z6'),replacement,part))
    assert max(map(len,groups(q8))) <= 2
    q9 = step(q8,p[7])
    result = dict(saved_source=path.name, saved_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        seed_or_center_enumerations=0,
        depth_eight_coefficient_identity=dict(coefficient_06=anf.polynomial_text(g8.get((0,6),set())),
            coefficient_36=anf.polynomial_text(g8.get((3,6),set())),
            xor_difference=anf.polynomial_text(diff),identical=not diff),
        raw_expansions={str(k):describe(p[k]) for k in (8,9)},
        after_depth_eight_compatibility={str(k):describe(q) for k,q in ((8,q8),(9,q9))},
        center_010_infinite={str(k):anf.polynomial_text(specialize(p[k],{1})) for k in (6,7,8,9)},
        center_0110110_zero_extended={str(k):anf.polynomial_text(specialize(p[k],{1,2,4,5})) for k in (6,7,8,9)},
        after_full_zero_run_reduction={
            '010_infinite':{str(k):anf.polynomial_text(zero_run_reduce(p[k],{1})) for k in (6,7,8,9)},
            '0110110_zero_extended':{str(k):anf.polynomial_text(zero_run_reduce(p[k],{1,2,4,5})) for k in (6,7,8,9)}},
        scope='Specified representations only; a surviving monomial is not a degree lower bound on actual masks.')
    BASE.joinpath('mask_degree_nine.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if 'expansions' not in k and 'compatibility' not in k},indent=2))
    for label, qs in [('raw',p),('after_compatibility',{8:q8,9:q9})]:
        for k in (8,9):
            print(label,k,'monomials',len(qs[k]),'cubics',
                  [(zs,anf.polynomial_text(cs)) for zs,cs in groups(qs[k]).items() if len(zs)>2])


if __name__ == '__main__':
    run()
