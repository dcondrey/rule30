"""Registered symbolic continuation at depths six and seven; no seed census."""
from __future__ import annotations
from pathlib import Path
import json
import mask_affinity as anf

# C_7 is needed at depth seven; it must not share a bit with Z_0.
anf.NV = 9


def split_mask_coefficients(polynomial):
    coefficients = {}
    for term in polynomial:
        zs = tuple(j for j in range(anf.NV) if term & (1 << (anf.NV+j)))
        if len(zs) < 2:
            continue
        cs = term & ((1 << anf.NV)-1)
        coefficients.setdefault(zs, set()).add(cs)
    out = []
    for zs, cs in sorted(coefficients.items()):
        between = sum(1 << j for j in range(zs[0]+1,zs[-1]))
        out.append(dict(mask_indices=list(zs),coefficient=anf.polynomial_text(cs),
                        vanishes_when_all_intervening_center_bits_zero=all(t & between for t in cs)))
    return out


def run():
    out=[]
    for depth in (6,7):
        polynomial=anf.column(depth,0)
        assert all(not (m >> (2*anf.NV)) for m in polynomial)
        for m in polynomial:
            zs=[j for j in range(anf.NV) if m & (1 << (anf.NV+j))]
            assert all(b-a>=3 for a,b in zip(zs,zs[1:]))
        interactions=split_mask_coefficients(polynomial)
        out.append(dict(depth=depth,monomial_count=len(polynomial),
                        maximum_mask_degree=max((len(v['mask_indices']) for v in interactions),default=1),
                        nonlinear_coefficients=interactions,
                        reduced_polynomial=anf.polynomial_text(polynomial)))
    return dict(depths=[6,7],seed_or_center_enumerations=0,
                reduction='C_i Z_i=0; Z_i Z_(i+1)=(1+C_(i+1))Z_i; '
                          'Z_i Z_(i+2)=(1+C_(i+1))(1+C_(i+2))Z_i; '
                          'same deterministic monomial reduction as mask_affinity.py',
                results=out,
                scope='A specified reduced expansion, not a complete quotient by all right-realizability identities.')


if __name__=='__main__':
    result=run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
