"""Finite checks of the coarse-prefix P2 reductions and exact OR pairing.

Proofs and scope are in RESULTS-p2-coarse-energy-and-or-pairing.md.
Generic inequalities are checked on ALL signs of lengths 1,2,4,8,16;
actual Rule 30 measurements are separately identified. No extrapolation.
"""
from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import sys

from center_column import center_column
from p2_time_index_walsh_probe import dyadic_block_energies, walsh_transform

HERE = Path(__file__).resolve().parent
LADDER = HERE / 'ladder' / 'ladder.py'
LADDER_SHA = '589ab8443e8e61a604561823335d1066eeac5d6b093800a70e8d4a1f943ff96e'
assert hashlib.sha256(LADDER.read_bytes()).hexdigest() == LADDER_SHA
spec = importlib.util.spec_from_file_location('p2_audit_frozen_ladder', LADDER)
ladder = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = ladder
spec.loader.exec_module(ladder)
FWD = ladder.FWD


def moments(z):
    running = maximum = 0
    for value in z:
        running += value
        maximum = max(maximum, abs(running))
    energies = dyadic_block_energies(z)
    spectrum = walsh_transform(z)
    return maximum, energies, max(map(abs, spectrum))


def exhaustive_inequalities():
    counts = []
    coarse_checks = energy_level_checks = 0
    for n in (1, 2, 4, 8, 16):
        count = 0
        k = n.bit_length()-1
        for z in itertools.product((-1, 1), repeat=n):
            m, energies, w = moments(z)
            h, e = sum(energies), max(energies)
            assert m**3 <= 16*n*e
            assert e <= h <= 8*n*m
            assert e <= 2*n*m
            for j, energy in enumerate(energies):
                assert energy <= min(n*(1 << j), w*w)
                energy_level_checks += 1
            for depth in range(1, k+1):
                remainder = (n >> depth)-1
                assert m <= depth*w+remainder
                assert max(0, m-remainder)**2 <= depth*h
                coarse_checks += 1
            if n > 1:
                pair_averages = [(z[i]+z[i+1])//2 for i in range(0, n, 2)]
                assert h == n+4*sum(dyadic_block_energies(pair_averages))
                change = sum(z[i] != z[i+1] for i in range(0, n, 2))
                corr = n-4*change
                assert w <= (n+abs(corr))//2
            count += 1
        counts.append(dict(length=n, signed_words=count))
    return dict(evidence='C', domain='all finite signed words, not a seed assertion',
                counts=counts, total_words=sum(r['signed_words'] for r in counts),
                coarse_depth_checks=coarse_checks, energy_level_checks=energy_level_checks)


def paired_base(k, r):
    return -1 if sum(((r >> j)&1)*((r >> (j+1))&1)
                     for j in range(0, k-1, 2)) % 2 else 1


def strictness_example():
    """Explicit non-Rule30 shells with W/N->0 but kW/N->infinity."""
    records = []
    for k in range(4, 17):
        n = 1 << k
        # m=floor(log_4(k)), so 4^m <= k < 4^(m+1).
        m = (k.bit_length()-1)//2
        length = n >> m
        z = [1 if r < length else paired_base(k, r) for r in range(n)]
        maximum, energies, w = moments(z)
        b = 1 << ((k+1)//2)
        p = 1 << ((k-m+1)//2)
        dc = sum(z)
        assert dc == b+length-p
        assert length <= dc <= w <= b+length-p
        assert (k+1)*sum(energies) >= n*n
        records.append(dict(k=k, length=n, m=m, overwritten_prefix=length,
                            dc=dc, W=w, M=maximum, H=sum(energies),
                            symbolic_dc=b+length-p))
    return dict(evidence='U+C', domain='explicit artificial sequence; NOT Rule30', records=records)


def scalar_neighbourhoods(steps, rule):
    row = {0: 1}
    result = []
    for t in range(steps):
        result.append(tuple(row.get(x, 0) for x in (-1, 0, 1)))
        row = {x: FWD[rule](row.get(x-1, 0), row.get(x, 0), row.get(x+1, 0))
               for x in range(-t-1, t+2)}
    return result


def packed_neighbourhoods(steps):
    off = steps+2
    row = 1 << off
    result = []
    for _ in range(steps):
        result.append(tuple((row >> (off+x))&1 for x in (-1, 0, 1)))
        row = (row << 1) ^ (row | (row >> 1))
    return result


def or_pairing():
    truth = []
    for l, c, r in itertools.product((0, 1), repeat=3):
        nxt = FWD[30](l, c, r)
        a = ((1-2*c)+(1-2*nxt))//2
        b = ((1-2*c)-(1-2*nxt))//2
        expected_a = int(c == 0 and l == r)-int(c == 1 and l == 0)
        expected_b = int(c == 0 and l != r)-int(c == 1 and l == 1)
        assert (a, b) == (expected_a, expected_b)
        truth.append(dict(neighbourhood=f'{l}{c}{r}', next=nxt, A=a, B=b))
    rows = packed_neighbourhoods(8192)
    assert rows[:256] == scalar_neighbourhoods(256, 30)
    assert bytes(c for _, c, _ in rows) == center_column(len(rows))
    records = []
    for k in range(1, 13):
        n = 1 << k
        z = [1-2*rows[t][1] for t in range(n, 2*n)]
        a, b = [], []
        histogram = [0]*8
        for t in range(n, 2*n, 2):
            l, c, r = rows[t]
            histogram[4*l+2*c+r] += 1
            nxt = FWD[30](l, c, r)
            assert nxt == rows[t+1][1]
            a.append(((1-2*c)+(1-2*nxt))//2)
            b.append(((1-2*c)-(1-2*nxt))//2)
        za, aa, bb = walsh_transform(z), walsh_transform(a), walsh_transform(b)
        assert all(za[2*i] == 2*aa[i] and za[2*i+1] == 2*bb[i] for i in range(n//2))
        assert sum(dyadic_block_energies(z)) == n+4*sum(dyadic_block_energies(a))
        change = sum(abs(value) for value in b)
        same = sum(abs(value) for value in a)
        bound = 2*max(change, same)
        w = max(map(abs, za))
        assert change+same == n//2 and w <= bound
        records.append(dict(k=k, N=n, W=w, paired_changes=change, paired_stays=same,
                            C_low_bit=n-4*change, triangle_bound=bound,
                            neighbourhood_histogram=histogram))
    # Existing exact witnesses: fixed all-zero row, and the 7x4 Rule30 torus.
    torus = [[int(b) for b in word] for word in ('0000001', '1000011', '0100110', '1111101')]
    for t, row in enumerate(torus):
        assert [FWD[30](row[(x-1)%7], row[x], row[(x+1)%7]) for x in range(7)] == torus[(t+1)%4]
    assert [row[0] for row in torus] == [0, 1, 0, 1]
    control90 = scalar_neighbourhoods(256, 90)
    assert [c for _, c, _ in control90] == [1]+[0]*255
    control_rows = []
    for k in range(1, 8):
        n = 1 << k
        m, energies, w = moments([1]*n)
        assert (m, w, sum(energies)) == (n, n, 2*n*n-n)
        control_rows.append(dict(k=k, N=n, M=m, W=w, H=sum(energies)))
    return dict(evidence='U+C+M', domain='truth identities universal; shell records lone-seed-specific',
                truth_table=truth, frozen_scalar_rows_checked=256,
                seed_records=records, rule30_periodic_torus=torus,
                rule90_seed_records=control_rows)


def unchanged_rule90_control():
    location = HERE/'ladder-rung2'
    sys.path.insert(0, str(location))
    from controls import rule90_control
    found = rule90_control(Tmax=10)
    assert all(item['L90_bijective'] and item['torus_ok'] for item in found)
    return dict(controls_sha256=hashlib.sha256((location/'controls.py').read_bytes()).hexdigest(),
                function='controls.rule90_control unchanged', records=found)


def main():
    result = dict(scope='No ladder rung reached; no Rule30 asymptotic estimate.',
                  frozen_ladder_sha256=LADDER_SHA,
                  inequalities=exhaustive_inequalities(), strictness=strictness_example(),
                  OR_pairing=or_pairing(), unchanged_rule90_control=unchanged_rule90_control())
    destination = HERE/'p2-coarse-energy-audit.json'
    encoded = json.dumps(result, indent=2)+'\n'
    if destination.exists():
        assert destination.read_text() == encoded
    else:
        destination.write_text(encoded)
    print(json.dumps(dict(artifact=str(destination), inequalities=result['inequalities'],
                          strictness_cases=len(result['strictness']['records']),
                          OR_truth_rows=len(result['OR_pairing']['truth_table']),
                          actual_seed_shells=len(result['OR_pairing']['seed_records']),
                          unchanged_rule90_controls=len(result['unchanged_rule90_control']['records'])), indent=2))


if __name__ == '__main__':
    main()
