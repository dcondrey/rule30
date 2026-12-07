"""Registered finite-cone mask-affinity check, stopping at its first obstruction.

This is not a seed-trace collision census or a PSI degree calculation.
The uniform claims have written proofs; finite witnesses refute local affine forms.
"""
from __future__ import annotations
from functools import lru_cache
from itertools import product
from pathlib import Path
import json


def bits(word, n):
    return [(word >> j) & 1 for j in range(n)]


def word(values):
    return ''.join(map(str, values))


def gate(a, b, c):
    return a ^ (b | c)


def right_mask(c, initial):
    row = initial + [0]*(len(c)+1)
    z = []
    for t in range(len(c)-1):
        z.append((1 ^ c[t]) & row[0])
        row = [gate(c[t] if j==0 else row[j-1], row[j], row[j+1])
               for j in range(len(row)-1)]
    return z


def reconstruct(c, z):
    cols = [c, [c[t+1] ^ c[t] ^ z[t] for t in range(len(z))]]
    while len(cols[-1]) > 1:
        a, b = cols[-1], cols[-2]
        cols.append([a[t+1] ^ (a[t] | b[t]) for t in range(len(a)-1)])
    return [a[0] for a in cols[1:]]


def affine_fit(observations, k):
    pivots = {}
    for z, data in sorted(observations.items()):
        v, rhs, combination = (1 << k) | z, data['value'], {z}
        while v:
            p = v.bit_length()-1
            if p not in pivots:
                pivots[p] = v, rhs, combination
                break
            old, out, sources = pivots[p]
            v ^= old
            rhs ^= out
            combination ^= sources
        else:
            if rhs:
                return sorted(combination)
    return None


def scalar_row(ones):
    if not ones:
        return set()
    # Independent numerical Rule 30 truth table.
    return {i for i in range(min(ones)-1,max(ones)+2)
            if (30 >> (4*int(i-1 in ones)+2*int(i in ones)+int(i+1 in ones))) & 1}


def certify_witness(c, masks, observations, k):
    witnesses = []
    xor_mask = xor_value = 0
    assert len(masks)%2==0
    for mask in masks:
        d = observations[mask]
        z, p = bits(mask,k), bits(d['right_seed'],k)
        b = reconstruct(c,z)
        initial = ({0} if c[0] else set()) | {-j for j,v in enumerate(b,1) if v} | {j for j,v in enumerate(p,1) if v}
        row = initial
        observed_c, observed_z = [], []
        for t in range(k+1):
            observed_c.append(int(0 in row))
            if t<k:
                observed_z.append(int(0 not in row and 1 in row))
                row = scalar_row(row)
        assert observed_c==c and observed_z==z and b[-1]==d['value']
        xor_mask ^= mask
        xor_value ^= d['value']
        witnesses.append(dict(mask=word(z), value=b[-1], right_seed=word(p),
                              initial_left=word(b), initial_ones=sorted(initial)))
    assert xor_mask==0 and xor_value==1
    return witnesses


# Boolean ANF polynomials are sets of monomials (bitsets of variables).
NV = 7


def add(*polys):
    out = set()
    for p in polys:
        out ^= p
    return out


def mul(a,b):
    out = set()
    for m in a:
        for n in b:
            out ^= {m | n}
    return out


def cv(t):
    return {1 << t}


def zv(t):
    return {1 << (NV+t)}


@lru_cache(None)
def reduce_monomial(m):
    cs = [j for j in range(NV) if m & (1<<j)]
    zs = [j for j in range(NV) if m & (1<<(NV+j))]
    if set(cs) & set(zs):
        return frozenset()
    for i in zs:
        for j in zs:
            if 1 <= j-i <= 2:
                # Zi Z(i+1)=(1+C(i+1))Zi and
                # Zi Z(i+2)=(1+C(i+1))(1+C(i+2))Zi.
                out = set()
                removed = m ^ (1<<(NV+j))
                middle = list(range(i+1,j+1))
                for selector in range(1<<len(middle)):
                    term = removed
                    for q, place in enumerate(middle):
                        if selector & (1<<q): term |= 1<<place
                    out ^= set(reduce_monomial(term))
                return frozenset(out)
    return frozenset({m})


def reduce_poly(p):
    out = set()
    for m in p:
        out ^= set(reduce_monomial(m))
    return out


@lru_cache(None)
def column(k,t):
    if k==0: return frozenset(cv(t))
    if k==1: return frozenset(add(cv(t+1),cv(t),zv(t)))
    a,b = column(k-1,t), column(k-2,t)
    return frozenset(reduce_poly(add(column(k-1,t+1),a,b,mul(a,b))))


def polynomial_text(p):
    terms = []
    for m in sorted(p):
        factors = [f'C{j}' for j in range(NV) if m & (1<<j)]
        factors += [f'Z{j}' for j in range(NV) if m & (1<<(NV+j))]
        terms.append('*'.join(factors) or '1')
    return ' + '.join(terms) or '0'


def evaluate(p,c,z):
    assignment = sum(v<<j for j,v in enumerate(c)) | sum(v<<(NV+j) for j,v in enumerate(z))
    return sum((m & assignment)==m for m in p)%2


def run():
    results=[]
    witness=None
    for k in (3,4,5,6):
        checked=0
        polynomial=column(k,0)
        for center in range(1<<(k+1)):
            c=bits(center,k+1)
            observations={}
            for seed in range(1<<k):
                z=right_mask(c,bits(seed,k))
                b=reconstruct(c,z)
                assert evaluate(polynomial,c,z)==b[-1]
                mask=sum(v<<j for j,v in enumerate(z))
                if mask in observations: assert observations[mask]['value']==b[-1]
                else: observations[mask]=dict(value=b[-1],right_seed=seed)
                checked+=1
            contradiction=affine_fit(observations,k)
            if contradiction is not None:
                witness=dict(depth=k,center=word(c),witnesses=certify_witness(c,contradiction,observations,k))
                break
        results.append(dict(depth=k,checked_center_seed_pairs=checked,
                            all_centers_passed=witness is None,
                            reduced_polynomial=polynomial_text(polynomial),
                            reduced_mask_degree=max((sum(bool(m&(1<<(NV+j))) for j in range(NV)) for m in polynomial),default=0)))
        if witness is not None: break
    return dict(registered_max_depth=6,results=results,first_affine_obstruction=witness,
                scope='Local finite-cone affine reconstruction only; no infinite trace-fiber assertion or LE counterexample.')


if __name__=='__main__':
    result=run()
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
