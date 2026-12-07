"""Bounded checks of the all-length inverse-front algebra and factorization.

No original frontiers are enumerated. Arrays count paths in finite
physical-column graphs to validate the specific exact and majorant
factorization identities; this is not a new mortality census.
"""
from __future__ import annotations
from functools import lru_cache
from itertools import product
from pathlib import Path
import hashlib
import json
import sys
import time
import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, origin, signature
from guarded_message_certificate import windows, projections, propose, envelope

START = time.monotonic()
OUT = ROOT / 'inverse-message-front.json'


def inverse(q, n, old_a0=0, new_b0=0):
    old_a, new_a, new_b = old_a0, q & 1, new_b0
    source = old_a
    for j in range(1, n+1):
        pair = (q >> (2*j-1)) & 3
        u, v = pair >> 1, pair & 1
        a = u ^ (v | new_a)
        b = v ^ (old_a | new_b)
        source |= (2*a+b) << (2*j-1)
        old_a, new_a, new_b = a, u, v
    return source


@lru_cache(None)
def delta(n):
    return graph(n)[0]


@lru_cache(None)
def message(n, tape, b, width=0):
    target = signature(tuple(map(int, tape)))
    h = np.zeros(2*4**n, dtype=np.int64)
    h[target:target+2] = 1
    if width:
        bags = windows(n, width)
        indices = projections(n, bags)
    for _ in range(b):
        h = h[delta(n)].sum(axis=1)
        if width:
            h = envelope(propose(h, indices, bags), indices)
    return h


def main():
    local_edges = exact_cases = min_cases = pin_comparisons = 0
    records = []
    for n in range(1, 7):
        d = delta(n)
        if n <= 4:
            for q in range(len(d)):
                for old_a, new_b in product((0,1), repeat=2):
                    p = inverse(q,n,old_a,new_b)
                    assert int(d[p,2*(q&1)+new_b]) == q
                    local_edges += 1
        if n <= 4:
            tapes = [''.join(map(str,x)) for x in product((0,1),repeat=n)]
        else:
            tapes = sorted({'0'*n,'1'*n,('01'*n)[:n],('10'*n)[:n],
                            '0'*(n//2)+'1'*(n-n//2),
                            '1'*(n//2)+'0'*(n-n//2),
                            ('001'*n)[:n],('110'*n)[:n]})
        for tape in tapes:
            representative = signature(tuple(map(int,tape)))
            states = np.arange(len(d),dtype=np.int64)
            for b in range(min(3,n-1)+1):
                assert time.monotonic()-START < 10, 'Certificate incomplete: time cap'
                if b:
                    representative = inverse(representative,n)
                k = b+1
                low_mask = 2*4**k-1
                tail_mask = (2*4**n-1) ^ low_mask
                match = (states & tail_mask) == (representative & tail_mask)
                high_pin_mask = sum(1 << (2*j) for j in range(b+1,n+1))
                low_pin_mask = sum(1 << (2*j-1) for j in range(b+2,n+1))
                pin_mask = high_pin_mask | low_pin_mask
                core = message(k,tape[:k],b)
                h = message(n,tape,b)
                assert np.array_equal(h,core[states & low_mask]*match)
                assert np.all((states[h>0]&pin_mask) == (representative&pin_mask))
                exact_cases += 1
                pin_comparisons += int(np.count_nonzero(h))
                for width in sorted({1,min(2,n),min(3,n),max(1,n-1),n}):
                    mh = message(n,tape,b,width)
                    mc = message(k,tape[:k],b,min(width,k))
                    assert np.array_equal(mh,mc[states & low_mask]*match), (n,tape,b,width)
                    assert np.all((states[mh>0]&pin_mask) == (representative&pin_mask))
                    min_cases += 1
                    pin_comparisons += int(np.count_nonzero(mh))
                records.append({'n':n,'tape':tape,'b':b,'core_depth':k,
                                'fixed_tail_integer':representative&tail_mask})
    sources = [Path(__file__),ROOT.parent.parent / 'docs/rule30/RESULTS-inverse-message-front.md',
               ROOT/'cumulative_history_transfer.py',ROOT/'guarded_message_certificate.py']
    result = {'scope':{'inverse_uncertainty_front_proved_by_induction':True,
                       'exact_backward_factorization_proved_by_induction':True,
                       'greedy_window_factorization_proved_by_induction':True,
                       'repeat_rate_proved':False,'mortality_proved':False,
                       'original_census_performed':False},
              'local_inverse_edges':local_edges,'exact_factorization_cases':exact_cases,
              'greedy_window_factorization_cases':min_cases,
              'nonzero_support_pin_comparisons':pin_comparisons,
              'records':records,'seconds':time.monotonic()-START,
              'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    OUT.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('records','sha256')},indent=2))


if __name__=='__main__':
    main()
