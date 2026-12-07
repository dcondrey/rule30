#!/usr/bin/env python3
"""Test a degree-based closing estimate for the marked Rule 30 Hankel route.

All results are finite. No asymptotic degree bound or Rule 30 P1 proof is claimed.
Standard library only. A polynomial in a formal variable is packed as an int.
"""
from __future__ import annotations
import argparse
import itertools
import json
from pathlib import Path


def mul(a: int, b: int) -> int:
    out = 0
    while b:
        low = b & -b
        out ^= a << (low.bit_length() - 1)
        b ^= low
    return out


def divexact(a: int, b: int) -> int:
    if not b:
        raise ZeroDivisionError('Zero polynomial divisor')
    q = 0
    while a and a.bit_length() >= b.bit_length():
        k = a.bit_length() - b.bit_length()
        q ^= 1 << k
        a ^= b << k
    if a:
        raise ArithmeticError('Polynomial division was not exact')
    return q


def conv(a: list[int], b: list[int], length: int) -> list[int]:
    out = [0] * length
    for i, x in enumerate(a[:length]):
        if x:
            for j, y in enumerate(b[:length-i]):
                if y:
                    out[i+j] ^= mul(x, y)
    return out


def inv(a: list[int]) -> list[int]:
    if not a or a[0] != 1:
        raise ValueError('Expected a series with constant coefficient one')
    out = [1]
    for n in range(1, len(a)):
        value = 0
        for k in range(1, n+1):
            value ^= mul(a[k], out[n-k])
        out.append(value)
    return out


def rows_bitwise(T: int) -> list[int]:
    row = 1
    rows = []
    for _ in range(T+1):
        rows.append(row)
        row = (row << 2) ^ ((row << 1) | row)
    return rows


def rows_truth_table(T: int) -> list[int]:
    row = [1]
    out = []
    for _ in range(T+1):
        out.append(sum(b << j for j, b in enumerate(row)))
        pad = [0, 0] + row + [0, 0]
        row = [(30 >> (4*pad[j]+2*pad[j+1]+pad[j+2])) & 1
               for j in range(len(row)+2)]
    return out


def from_source(B: list[int]) -> list[int]:
    """C(1+eps,z)=CT B/(1+eps*(1+Q*B)), then change eps to u+1."""
    L = len(B)
    S = [0] + [B[n] ^ mul(7, B[n-1]) for n in range(1, L)]
    G = B[:]
    c = [0] * L
    for j in range((L-1)//2+1):
        power, k = 0, j
        while True:
            power ^= 1 << k
            if k == 0:
                break
            k = (k-1) & j
        for n, p in enumerate(G):
            if (p >> n) & 1:
                c[n] ^= power
        G = conv(G, S, L)
    return c


def from_excursions(B: list[int]) -> list[int]:
    """Independently expand CT [Q+u*(B^-1+Q)]^-1 about u=0."""
    L = len(B)
    Q = [1, 7] + [0] * (L-2)
    E = [a ^ b for a, b in zip(inv(B), Q)]
    IQ = inv(Q)
    EI = conv(E, IQ, L)
    G = IQ[:]
    out = [0] * L
    for j in range((L-1)//2+1):
        for n, p in enumerate(G):
            out[n] ^= ((p >> n) & 1) << j
        G = conv(G, EI, L)
    return out


def det_bareiss(matrix: list[list[int]]) -> int:
    A = [r[:] for r in matrix]
    n, previous = len(A), 1
    for k in range(n-1):
        pivot_row = next((i for i in range(k, n) if A[i][k]), None)
        if pivot_row is None:
            return 0
        A[k], A[pivot_row] = A[pivot_row], A[k]
        pivot = A[k][k]
        for i in range(k+1, n):
            for j in range(k+1, n):
                A[i][j] = divexact(mul(pivot, A[i][j]) ^
                                   mul(A[i][k], A[k][j]), previous)
            A[i][k] = 0
        previous = pivot
    return A[-1][-1] if n else 1


def det_permutations(A: list[list[int]]) -> int:
    out = 0
    for p in itertools.permutations(range(len(A))):
        v = 1
        for i, j in enumerate(p):
            v = mul(v, A[i][j])
        out ^= v
    return out


def rank_at_one(A: list[list[int]]) -> int:
    basis: dict[int, int] = {}
    for row in A:
        x = sum((p.bit_count() & 1) << j for j, p in enumerate(row))
        while x:
            pivot = x.bit_length()-1
            if pivot not in basis:
                basis[pivot] = x
                break
            x ^= basis[pivot]
    return len(basis)


def one_valuation(p: int) -> int | None:
    if not p:
        return None
    value = 0
    while p.bit_count() % 2 == 0:
        p = divexact(p, 3)
        value += 1
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-order', type=int, default=33)
    parser.add_argument('--output', type=Path, default=Path('degree_closing_results.json'))
    args = parser.parse_args()
    if not 7 <= args.max_order <= 40:
        parser.error('This bounded audit supports orders 7 through 40')
    T = 2*args.max_order-2
    B = rows_bitwise(T)
    assert B == rows_truth_table(T)
    c = from_source(B)
    assert c == from_excursions(B)
    assert [p.bit_count() & 1 for p in c] == [(row >> t) & 1 for t, row in enumerate(B)]
    results = []
    for n in range(1, args.max_order+1):
        A = [[c[i+j] for j in range(n)] for i in range(n)]
        p = det_bareiss(A)
        if n <= 7:
            assert p == det_permutations(A)
        r = rank_at_one(A)
        degree = p.bit_length()-1 if p else None
        uval = (p & -p).bit_length()-1 if p else None
        nu = one_valuation(p)
        spread = degree-uval if p else None
        lb = max(0, n-spread//2) if p else 0
        if p:
            assert uval >= n-1
            assert all((j-(n-1)) % 2 == 0 for j in range(p.bit_length()) if p >> j & 1)
            assert nu % 2 == 0 and nu <= spread
            assert n-nu//2 <= r and lb <= r
        results.append({'order': n, 'polynomial_hex': hex(p), 'degree': degree,
                        'valuation_at_zero': uval, 'degree_spread': spread,
                        'valuation_at_one': nu, 'degree_only_rank_lower_bound': lb,
                        'actual_rank': r})
    assert results[9]['degree_spread'] == 20
    assert results[11]['degree_spread'] == 32
    assert results[32]['degree_spread'] == 348 if args.max_order >= 33 else True
    report = {'status': 'PASS',
              'scope': 'Finite test of a proposed degree-only closing estimate. No P1 proof and no asymptotic assertion.',
              'max_order': args.max_order, 'diagram_horizon': T,
              'independent_checks': ['truth-table versus bitwise physical evolution',
                                     'source expansion versus excursion inversion for all marked moments',
                                     'Bareiss versus permutation determinant through order 7'],
              'results': results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'max_order': args.max_order,
                      'sample_results': [r for r in results if r['order'] in (5,7,10,12,33)]}, indent=2))

if __name__ == '__main__':
    main()
