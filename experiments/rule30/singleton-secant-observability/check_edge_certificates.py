#!/usr/bin/env python3
"""Finite same-orbit observation certificates. No uniform P1 conclusion.

Physical position zero is the original singleton. Rule 30 is taken from its
8-entry truth table. The dual and forward propagators use the same exact
polarization, but traverse the space-time computation in opposite directions.
Python standard library only.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path


def rule(a: int, b: int, c: int) -> int:
    return (30 >> (4*a + 2*b + c)) & 1


def orbit(horizon: int) -> list[int]:
    bits = [1]
    packed = 1
    rows = []
    for t in range(horizon + 1):
        assert packed == sum(b << i for i,b in enumerate(bits))
        rows.append(packed)
        if t != horizon:
            padded = [0,0] + bits + [0,0]
            bits = [rule(*padded[i:i+3]) for i in range(len(bits)+2)]
            packed = (packed << 2) ^ ((packed << 1) | packed)
    return rows


def reduce(v: int, basis: dict[int, tuple[int,int]]) -> tuple[int,int]:
    witness = 0
    while v:
        top = v.bit_length()-1
        if top not in basis:
            break
        b,w = basis[top]
        v ^= b
        witness ^= w
    return v,witness


def positions(v: int) -> list[int]:
    return [i for i in range(v.bit_length()) if (v >> i) & 1]


def dual_rows(rows: list[int], T: int, p: int, N: int) -> list[int]:
    r = T+p
    offset = r+N+3
    xs = [rows[T+k] << (offset-(T+k)) for k in range(N)]
    ys = [rows[T+p+k] << (offset-(T+p+k)) for k in range(N)]
    mask = (1 << (2*r+1))-1
    answer = []
    for n in range(N+1):
        v = 1 << offset
        for k in range(n-1,-1,-1):
            v = (v >> 1) ^ (v & ~(xs[k] >> 1)) ^ ((v & ~ys[k]) << 1)
        answer.append((v >> (offset-r)) & mask)
    return answer


def forward_rows(rows: list[int], T: int, p: int, N: int) -> list[int]:
    r = T+p
    offset = r+N+3
    xs = [rows[T+k] << (offset-(T+k)) for k in range(N)]
    ys = [rows[T+p+k] << (offset-(T+p+k)) for k in range(N)]
    answer = [0]*(N+1)
    for j in range(-r,r+1):
        v = 1 << (offset+j)
        for k in range(N+1):
            answer[k] |= ((v >> offset)&1) << (j+r)
            if k<N:
                v = (v << 1) ^ (v & ~(xs[k] >> 1)) ^ ((v >> 1) & ~ys[k])
    return answer


def certificate(observations: list[int]) -> tuple[int,list[int]] | None:
    basis = {}
    for n,v in enumerate(observations):
        residue, witness = reduce(v,basis)
        if residue:
            basis[residue.bit_length()-1] = (residue,witness^(1 << n))
        residue,witness = reduce(1,basis)
        if residue == 0:
            times = positions(witness)
            total = 0
            for t in times:
                total ^= observations[t]
            assert total == 1
            return n,times
    return None


def run() -> dict:
    onsets = [0,1,2,5,10,20]
    max_period = 40
    rows = orbit(180)
    cases = []
    for T in onsets:
        for p in range(1,max_period+1):
            # A search ceiling only, not an asserted universal upper bound.
            N = T+p+40
            obs = dual_rows(rows,T,p,N)
            assert obs == forward_rows(rows,T,p,N)
            r=T+p
            defect = (rows[T] << p) ^ rows[T+p]
            assert defect & 1
            for n,v in enumerate(obs):
                expected = ((rows[T+n] >> (T+n)) ^
                            (rows[T+p+n] >> (T+p+n))) & 1
                assert ((v & defect).bit_count() & 1) == expected
            result = certificate(obs)
            if result is None:
                cases.append({'T':T,'p':p,'search_horizon':N,
                              'result':'not recovered within cutoff'})
                continue
            n,times = result
            cases.append({'T':T,'p':p,'source_interval':[-r,r],
                          'source_coordinate':-r,'horizon':n,
                          'observation_times':times,
                          'observation_rows_hex':[hex(obs[t]) for t in times]})
    assert len(cases)==240
    assert all('horizon' in c for c in cases)
    origin_rows = {}
    for p in range(1,max_period+1):
        N=max(c['T']+c['horizon'] for c in cases if c['p']==p)
        origin_rows[p]=dual_rows(rows,0,p,N)
    for c in cases:
        times=[c['T']+n for n in c['observation_times']]
        total=0
        for n in times:
            total ^= origin_rows[c['p']][n]
        assert total == 1
        c['origin_source_interval']=[-c['p'],c['p']]
        c['origin_observation_times']=times
        c['origin_observation_rows_hex']=[hex(origin_rows[c['p']][n]) for n in times]
    return {'scope':'240 exact finite-support certificates; no uniform bound, no proof of P1.',
            'status':'PASS', 'onsets':onsets,'periods':[1,max_period],
            'coordinate_convention':'source -T-p is bit zero of restricted observation rows',
            'polarization':'d_next[i] = d[i-1] xor (1 xor x[i+1])*d[i] xor (1 xor y[i])*d[i+1]',
            'independent_checks':'truth-table vs packed orbit; forward impulses vs backward adjoint; replay every certificate',
            'cases':cases}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('edge_certificates.json'))
    args=parser.parse_args()
    result=run()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))
