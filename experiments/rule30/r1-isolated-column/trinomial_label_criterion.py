"""Audit of the complete periodic-label criterion for a Rule150 source.

Let T=2^a*d, d odd, and let H be a power of 2 with H>=R+1 and
2^a|H. For 0<=p<H and |x|<=R+1, Frobenius and finite support give

 z(H*n+p,x)=z(p,x) XOR u(n)*(z(p,x-H) XOR z(p,x+H)),
 u(n)=v2(n+1) mod2.

Thus each local window has exactly two possible words A_p,B_p. A lookup
with clock T, restricted to n=j mod d, has a fixed phase and reads one of
these words. The selector u(d*k+j) is aperiodic for every odd d and j.

Proof of that last statement: suppose its eventual period is q. Put
s=v2(d*q)=v2(q). Choose arbitrarily large k with v2(d*k+j+1)=m>s
and m of parity opposite s; odd d is invertible modulo 2^(m+1), so
such k exist. Then v2(d*(k+q)+j+1)=s, giving a contradiction.

Consequently a column label is eventually periodic iff all A/B pairs
agree; in that case it is purely H*d-periodic. Once the centre pairs agree,
the masked neighbour is aperiodic iff some pair differs where the centre
label is zero. This does not prescribe that the centre period divide T.
"""
from __future__ import annotations
import json
from pathlib import Path
from trinomial_lift_audit import direct_row, window

HERE = Path(__file__).resolve().parent


def bit(t,x):
    return (direct_row(t,150) >> (t+x)) & 1 if t+x>=0 else 0


def selector(n):
    return (((n+1)&-(n+1)).bit_length()-1) % 2


def main():
    checks, rows = 0, []
    for radius in range(1,7):
        for period in (4,40):
            odd = period
            while odd % 2 == 0:
                odd //= 2
            H = 1
            while H < radius+1 or H % (period//odd):
                H *= 2
            pairs = {}
            for x in (0,1):
                for p in range(H):
                    A, B = window(p,x,radius,150), window(H+p,x,radius,150)
                    for n in range(128):
                        got = window(H*n+p,x,radius,150)
                        assert got == (B if selector(n) else A)
                        checks += 1
                    pairs[x,p] = (A,B)
            for j in range(odd):
                for wanted in (0,1):
                    witnesses = [n for n in range(j,4096,odd) if selector(n)==wanted]
                    assert witnesses
                # Exact modular witnesses separating any proposed small period.
                for q in range(1,33):
                    s = (q & -q).bit_length()-1
                    m = s+1
                    modulus = 1 << (m+1)
                    k = ((1<<m)-j-1) * pow(odd,-1,modulus) % modulus
                    k += modulus * 100
                    assert selector(odd*k+j) != selector(odd*(k+q)+j)
            rows.append(dict(radius=radius,lookup_period=period,H=H,
                             odd_clock_part=odd,periodic_label_period_bound=H*odd,
                             centre_distinct_pairs=sum(a!=b for (x,p),(a,b) in pairs.items() if x==0),
                             neighbour_distinct_pairs=sum(a!=b for (x,p),(a,b) in pairs.items() if x==1)))
    result = dict(evidence='U/C',window_formula_checks=checks,
                  sampled_coarse_times=128,criteria=rows,
                  odd_progression_aperiodicity='symbolic modular-valuation proof in module docstring')
    output = HERE / 'trinomial_label_criterion.json'
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__ == '__main__':
    main()
