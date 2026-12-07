"""Direct two-step original fiber Q_2 of the witness endpoints cited in RESULTS-cap18-open-seam-lifetimes.md.

Q_2 counts legal originals (first high bit 1) of the same length whose two
panel/cert33.py updates both survive, emit the given first scalar, and produce
the given full second endpoint. The count is a product automaton over both scans
with state (a, u, v, U, V); periodic stretches use exact integer matrix powers.
It is checked against brute-force enumeration of every short original and
against the 18-member capacity-18 fiber P 0^k S of the capacity-18 report.
"""
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np

import cap18_lifetime_census as census

HERE = Path(__file__).resolve().parent
STATES = list(itertools.product((0, 1), repeat=5))
INDEX = {s: i for i, s in enumerate(STATES)}


def matrix(symbol):
    """Original symbols taking a state to its successor while emitting this second-image symbol."""
    m = np.zeros((32, 32), dtype=object)
    for i, (a, u, v, U, V) in enumerate(STATES):
        for a2, b2 in itertools.product((0, 1), repeat=2):
            v2 = v ^ (a | b2)
            u2 = u ^ (v2 | a2)
            V2 = V ^ (u | v2)
            U2 = U ^ (V2 | u2)
            if 2*U2+V2 == symbol:
                m[i, INDEX[a2, u2, v2, U2, V2]] += 1
    return m


STEP = [matrix(y) for y in range(4)]


def block(word):
    m = np.identity(32, dtype=object)
    for ch in word:
        m = m.dot(STEP[int(ch)])
    return m


def power(m, k):
    out = np.identity(32, dtype=object)
    while k:
        if k & 1:
            out = out.dot(m)
        m = m.dot(m)
        k >>= 1
    return out


def trim(segments, n):
    """Drop the last n symbols from a list of (word, repeats) segments."""
    segs = [(w, k) for w, k in segments if w and k]
    while n:
        w, k = segs.pop()
        if k > 1:
            segs += [(w, k-1), (w, 1)]
        elif len(w) > n:
            segs.append((w[:-n], 1))
            n = 0
        else:
            n -= len(w)
    return segs


def last_symbols(segments, n):
    out = ''
    for w, k in reversed([(w, k) for w, k in segments if w and k]):
        out = w*min(k, n)+out
        if len(out) >= n:
            break
    return out[-n:]


def q2(segments, s0):
    """Fiber of the full second endpoint: its bulk through the automaton, then both guards."""
    bulk = trim(segments, 2)
    birth, final = map(int, last_symbols(segments, 2))
    (w0, k0), rest = bulk[0], bulk[1:]
    first = int(w0[0])
    if first >> 1 != 1:
        return 0
    vec = np.zeros(32, dtype=object)
    vec[INDEX[1, 1, first & 1, 1, first & 1]] = 1
    vec = vec.dot(block(w0[1:]))
    if k0 > 1:
        vec = vec.dot(power(block(w0), k0-1))
    for w, k in rest:
        vec = vec.dot(power(block(w), k))
    count = 0
    for i, (a, u, v, U, V) in enumerate(STATES):
        if not vec[i] or u != v or v != s0:
            continue
        Vr = V ^ (u | (1 ^ s0))
        Ur = U ^ 1
        if 2*Ur+Vr == birth and Ur == Vr and final == 2+(1 ^ Vr):
            count += vec[i]
    return int(count)


def endpoint_segments(fam, a, b):
    return [(fam['prefix'], 1), (fam['body1'], a), (fam['seam'], 1), (fam['body2'], b), (fam['suffix'], 1)]


def brute_force(r):
    """Every legal original of length r: exact (full second endpoint, s0) -> fiber size."""
    table = {}
    for tail in itertools.product(range(4), repeat=r-1):
        for first in (2, 3):
            w = (first,)+tail
            a, b = [x >> 1 for x in w], [x & 1 for x in w]
            a, b, ok0, s0 = census.oracle.direct_step(a, b, 1)
            if not ok0:
                continue
            a, b, ok1, _ = census.oracle.direct_step(a, b, 1)
            if ok1:
                key = (''.join(str(2*x+y) for x, y in zip(a, b)), s0)
                table[key] = table.get(key, 0)+1
    return table


def main():
    checks = 0
    for r in range(1, 8):
        for (endpoint, s0), size in brute_force(r).items():
            assert q2([(endpoint, 1)], s0) == size, (endpoint, s0, size)
            checks += 1
    known = [q2([('30322', 1), ('2', k), ('121032', 1)], 0) for k in range(8)]
    assert known == [18]*8, known

    cited = [(8, 753, 12291), (15, 0, 11630084), (15, 30, 479146), (15, 1534, 42986), (15, 1534, 15247338), (23, 533, 25052), (23, 533, 2533308),
             (34, 20, 1144), (34, 20, 8964344)]
    witnesses = []
    for index, a, b in cited:
        fam = census.family(index)
        witnesses.append({'index': index, 'a': a, 'b': b, 'initial_tape': fam['initial_tape'],
                          'Q2': q2(endpoint_segments(fam, a, b), int(fam['initial_tape'][0]))})
    small = {}
    for index in (5, 8, 12, 15, 23, 27, 34):
        fam = census.family(index)
        small[str(index)] = sorted({q2(endpoint_segments(fam, a, b), int(fam['initial_tape'][0]))
                                    for a in range(8) for b in range(8)})
    report = {'schema': 'rule30.cap18-witness-fibers.v1',
              'brute_force_endpoint_scalar_pairs_checked': checks, 'brute_force_original_lengths': [1, 7],
              'fiber_of_30322_2k_121032_for_k_0_to_7': known,
              'witnesses': witnesses, 'fiber_values_over_a_b_below_8': small,
              'source_sha256': {p.relative_to(HERE).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in (Path(__file__).resolve(), HERE/'cap18_lifetime_census.py',
                                          HERE/'panel/cert33.py')}}
    (HERE/'cap18-witness-fibers.json').write_text(json.dumps(report, indent=1)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'source_sha256'}, indent=1))


if __name__ == '__main__':
    main()
