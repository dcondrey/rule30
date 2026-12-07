"""Exact construction checks for the written row-parity delay theorem.

Uses no third-party dependencies. Prints a certificate; --write also saves
verification.json beside this file. Does not run a singleton period search.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from pathlib import Path


def step(s: set[int], rule: int = 30) -> set[int]:
    candidates = {i + d for i in s for d in (-1, 0, 1)}
    return {i for i in candidates if (rule >> (
        4 * ((i - 1) in s) + 2 * (i in s) + ((i + 1) in s))) & 1}


def trace(s: set[int], horizon: int, rule: int = 30) -> list[int]:
    out = []
    for _ in range(horizon + 1):
        out.append(len(s) & 1)
        s = step(s, rule)
    return out


def packed_trace(s: set[int], horizon: int) -> list[int]:
    if not s:
        return [0] * (horizon + 1)
    left = min(s)
    row = sum(1 << (i - left) for i in s)
    out = []
    for _ in range(horizon + 1):
        out.append(row.bit_count() & 1)
        row = (row << 2) ^ ((row << 1) | row)
    return out


def source(n: int) -> set[int]:
    return {0} if n == 0 else {0, 2 * n - 1}


def build(word: list[int], basis: list[list[int]]) -> tuple[set[int], list[int]]:
    n = len(word) - 1
    coefficients = []
    for t in range(n + 1):
        coefficients.append(word[t] ^ (sum(
            coefficients[j] * basis[j][t] for j in range(t)) & 1))
    spacing = max(1, 4 * n)
    seed = {spacing * j + i for j, b in enumerate(coefficients)
            if b for i in source(j)}
    return seed, coefficients


def verify() -> dict:
    # Polynomial identity, checked locally for every pair of input triples.
    for a in itertools.product((0, 1), repeat=3):
        for b in itertools.product((0, 1), repeat=3):
            f = lambda v: v[0] ^ (v[1] | v[2])
            lhs = f(tuple(x ^ y for x, y in zip(a, b))) ^ f(a) ^ f(b)
            assert lhs == (a[1] & b[2]) ^ (b[1] & a[2])
    n = 8
    basis = [trace(source(j), n) for j in range(n + 1)]
    for j, v in enumerate(basis):
        assert v[:j + 1] == [0] * j + [1]
        assert v == packed_trace(source(j), n)
    constructions = []
    for bits in ('000000000', '111111111', '101001011',
                 '000000001', '110010100'):
        word = list(map(int, bits))
        seed, coefficients = build(word, basis)
        assert trace(seed, n) == word == packed_trace(seed, n)
        assert len(seed) <= 2 * n + 1
        assert not seed or (min(seed) >= 0 and max(seed) <= 4*n*n + 2*n - 1)
        constructions.append(dict(word=bits, coefficients=coefficients,
                                   seed=sorted(seed)))
    nonzero_zero = source(n + 1)
    assert trace(nonzero_zero, n) == [0] * (n + 1)
    shifted = {5, 6}
    pi = sum((i + 1) in shifted for i in shifted) & 1
    bad_pi = sum(i in shifted and i+1 in shifted
                 for i in range(-len(shifted), len(shifted))) & 1
    assert pi == 1 and bad_pi == 0 and step(shifted) == {4, 5, 7}
    for j in range(1, n + 1):
        assert trace({0, 2*j}, j) == [0] * (j + 1)
        assert trace(source(j), n, rule=150) == [0] * (n + 1)
    base = Path(__file__).resolve().parent
    root = base.parents[2]
    return dict(
        status='verified', date='2026-09-26', horizon=n,
        scope='Finite implementation controls; all-length theorem is a written proof.',
        local_cross_term_cases=64,
        basis=[dict(n=j, seed=sorted(source(j)),
                    word=''.join(map(str, v))) for j, v in enumerate(basis)],
        constructions=constructions,
        nonzero_all_zero_word_seed=sorted(nonzero_zero),
        controls=dict(shifted_pair=sorted(shifted), correct_pi=pi, wrong_pi=bad_pi,
                      shifted_output=sorted(step(shifted)),
                      wrong_even_gaps_rejected=list(range(1, n + 1)),
                      rule150_delayed_one_rejected=list(range(1, n + 1))),
        inputs=[dict(path=p.relative_to(root).as_posix(),
                     sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                for p in (base/'RESULTS.md', Path(__file__).resolve())])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = verify()
    output = json.dumps(result, indent=2) + '\n'
    if args.write:
        Path(__file__).with_name('verification.json').write_text(output)
    print(output, end='')
