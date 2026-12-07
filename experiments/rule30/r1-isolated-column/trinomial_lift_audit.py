"""Independent exact dyadic window closure for linear ECA 90 and 150.

The proof uses the polynomial identities P(X)^(2t)=P(X^2)^t in F2[X].
All-time contexts arise by finite transition closure, not bounded evolution.
"""
from __future__ import annotations
from collections import deque
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'r1-zero-set-attack' / 'construction'))
from r90_exact_contexts import exact_contexts as carry_contexts


def child(word, radius, et, ex, rule):
    answer = 0
    for j in range(-radius, radius+1):
        k, parity = divmod(ex+j, 2)
        def bit(index):
            assert -radius <= index <= radius
            return (word >> (index+radius)) & 1
        if et == 0:
            value = 0 if parity else bit(k)
        elif parity:
            value = bit(k) ^ bit(k+1)
        else:
            value = bit(k) if rule == 150 else 0
        answer |= value << (j+radius)
    return answer


def closure(radius, period, spatial, rule):
    assert radius >= 1
    witnesses = {}
    for x in range(-radius, radius+1):
        witnesses[0, x % spatial, 1 << (radius-x)] = (0,x)
    for xc in range(spatial):
        witnesses[0,xc,0] = (0,xc+spatial*(radius+1))
    queue = deque(witnesses)
    while queue:
        state = queue.popleft()
        tp,xp,word = state
        t,x = witnesses[state]
        for et in (0,1):
            for ex in (0,1):
                following = ((2*tp+et)%period, (2*xp+ex)%spatial,
                             child(word,radius,et,ex,rule))
                if following not in witnesses:
                    witnesses[following] = (2*t+et,2*x+ex)
                    queue.append(following)
    return witnesses


def direct_row(t, rule):
    # Row coordinates x=-t,...,t; multiplication by 1+X^2 or 1+X+X^2.
    row, exponent, spacing = 1, t, 1
    while exponent:
        if exponent & 1:
            row = (row ^ (row << (2*spacing)) ^
                   ((row << spacing) if rule == 150 else 0))
        exponent >>= 1
        spacing <<= 1
    return row


def window(t,x,radius,rule):
    row = direct_row(t,rule)
    return sum(((row >> (x+j+t)) & 1 if x+j+t >= 0 else 0) << (j+radius)
               for j in range(-radius,radius+1))


def main():
    results = []
    for radius in range(1,6):
        got90 = closure(radius,4,14,90)
        old90, _ = carry_contexts(radius,4,14)
        assert set(got90) == set(old90)
        for rule in (90,150):
            got = got90 if rule == 90 else closure(radius,4,14,rule)
            for (p,xc,w),(t,x) in got.items():
                assert t%4 == p and x%14 == xc
                assert window(t,x,radius,rule) == w
            observed = set()
            checked = 0
            row = 1
            for t in range(512):
                for x in range(-t-radius-14,t+radius+15):
                    w = sum(((row >> (x+j+t)) & 1 if x+j+t >= 0 else 0) << (j+radius)
                            for j in range(-radius,radius+1))
                    key = (t%4,x%14,w)
                    assert key in got
                    observed.add(key)
                    checked += 1
                row = (row ^ (row << 2) ^ ((row << 1) if rule == 150 else 0))
            assert observed == set(got)
            results.append(dict(rule=rule,radius=radius,contexts=len(got),
                                transitions=4*len(got),bounded_checks=checked,
                                bounded_horizon=511,witnesses_verified=len(got),
                                exact_closure=True))
    for t in range(4096):
        assert window(t,0,1,150) & 2
        r = (window(t,0,1,150) >> 2) & 1
        valuation = ((t+1) & -(t+1)).bit_length()-1
        assert r == valuation % 2
    result = dict(evidence='U/C',results=results,
                  source_neighbour_valuation_checks=4096,
                  source90_contexts_equal_independent_carry_closure=True)
    output = HERE / 'trinomial_lift_audit.json'
    assert not output.exists()
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)


if __name__ == '__main__':
    main()
