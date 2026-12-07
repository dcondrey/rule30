"""Exact checks for the ordered-energy P2 criterion; no asymptotic inference.

The report contains the proofs. Exhaustive signed-word checks calibrate the
inequalities, and lone-seed records only test their finite specialization.
"""
from __future__ import annotations

import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path

from center_column import center_column
from p2_coarse_energy_audit import FWD, LADDER_SHA, unchanged_rule90_control

HERE = Path(__file__).resolve().parent


def ordered_levels(z):
    blocks = list(z)
    energies, losses = [], []
    while True:
        energies.append(sum(v*v for v in blocks))
        if len(blocks) == 1:
            return energies, losses
        losses.append(sum((blocks[i]-blocks[i+1])**2
                          for i in range(0, len(blocks), 2)))
        blocks = [blocks[i]+blocks[i+1] for i in range(0, len(blocks), 2)]


def verify_word(z):
    n = len(z)
    energies, losses = ordered_levels(z)
    # Independent direct interval sums, with no tree merging.
    direct = [sum(sum(z[a:a+(1 << j)])**2
                  for a in range(0, n, 1 << j))
              for j in range(n.bit_length())]
    assert energies == direct
    maximum = max(abs(sum(z[:u])) for u in range(n+1))
    product = Fraction(1)
    counts = [0, 0, 0]
    for j, e in enumerate(energies):
        length = 1 << j
        assert product == Fraction(e, n*length)
        # Squared form avoids floating-point comparisons.
        assert max(0, maximum-(length-1))**2 <= (n//length)*e
        for h, numerator in enumerate((1, 2, 3)):
            assert e*4**counts[h] <= n*length*(4-numerator)**counts[h]
        if j < len(losses):
            d = losses[j]
            assert energies[j+1] == 2*e-d
            assert 0 <= d <= 2*e
            delta = Fraction(d, 2*e) if e else Fraction(0)
            product *= 1-delta
            for h, numerator in enumerate((1, 2, 3)):
                counts[h] += int(e > 0 and 4*d >= numerator*2*e)
    return energies, losses, maximum


def exhaustive():
    records = []
    for n in (1, 2, 4, 8, 16):
        for z in itertools.product((-1, 1), repeat=n):
            verify_word(z)
        records.append(dict(length=n, words=1 << n,
                            level_checks=(1 << n)*n.bit_length()))
    return dict(evidence='C', domain='all signed words of the listed lengths',
                records=records, words=sum(r['words'] for r in records),
                level_checks=sum(r['level_checks'] for r in records))


def expanding_seed(steps, rule):
    # Expanding coordinates: at time t the centre is bit t.
    row = 1
    out = []
    for t in range(steps):
        out.append((row >> t)&1)
        row = (row << 2) ^ (((row << 1) | row) if rule == 30 else row)
    return bytes(out)


def scalar_seed(steps, rule):
    row = {0: 1}
    out = []
    for t in range(steps):
        out.append(row.get(0, 0))
        row = {x: FWD[rule](row.get(x-1, 0), row.get(x, 0), row.get(x+1, 0))
               for x in range(-t-1, t+2)}
    return bytes(out)


def seed_records():
    c = center_column(8192)
    assert c == expanding_seed(len(c), 30)
    assert c[:256] == scalar_seed(256, 30)
    records, no_loss = [], []
    for k in range(1, 13):
        n = 1 << k
        shell = c[n:2*n]
        # Prefix verification uses a linear pass here; exhaustive checks above
        # independently cover the general inequality without a long census.
        e, d = ordered_levels([1-2*v for v in shell])
        prefix = maximum = 0
        for value in shell:
            prefix += 1-2*value
            maximum = max(maximum, abs(prefix))
        cut = max(0, k-(k-1).bit_length())
        length = 1 << cut
        good = sum(e[j] > 0 and 2*d[j] >= e[j] for j in range(cut))
        assert e[cut]*4**good <= n*length*3**good
        assert max(0, maximum-length+1)**2 <= (n//length)*e[cut]
        records.append(dict(k=k, N=n, E=e, D=d, M=maximum, cutoff=cut,
                            quarter_loss_steps_before_cutoff=good,
                            cutoff_normalized_energy=str(Fraction(e[cut], n*length))))
        for j in range(k):
            if e[j] and d[j] == 0:
                sums = [sum(1-2*v for v in shell[a:a+(1 << j)])
                        for a in range(0, n, 1 << j)]
                no_loss.append(dict(k=k, j=j, E=e[j], D=d[j], block_sums=sums,
                                    shell_sha256=hashlib.sha256(shell).hexdigest(),
                                    bits=''.join(map(str, shell)) if n <= 16 else None))
    assert [(r['k'], r['j']) for r in no_loss] == [(2, 0), (11, 10)]
    assert no_loss[1]['block_sums'] == [-2, -2]
    return dict(evidence='M+C', domain='actual lone seed, 12 finite shells only',
                independently_generated_bits=len(c), frozen_scalar_rows=256,
                records=records, zero_loss_steps=no_loss)


def squared_mean_witness():
    # Replay the previously certified period-14 diagrams using frozen gates.
    words = ('01110010011000', '11001000000100')
    result = []
    for word in words:
        row = tuple(map(int, word))
        rows = []
        for _ in range(8):
            rows.append(row)
            row = tuple(FWD[30](row[x-1], row[x], row[(x+1)%14]) for x in range(14))
        s4 = [sum(1-2*rows[t][x] for t in range(4)) for x in range(14)]
        s8 = [sum(1-2*rows[t][x] for t in range(8)) for x in range(14)]
        result.append(dict(initial_word=word, four_step_sums=s4, eight_step_sums=s8))
    assert result[0]['four_step_sums'] == result[1]['four_step_sums']
    assert [r['eight_step_sums'][3] for r in result] == [0, 4]
    assert max(map(abs, result[1]['four_step_sums'])) == 2
    assert max(map(abs, result[1]['eight_step_sums'])) == 6
    return dict(evidence='U+C', domain='explicit periodic rows, NOT lone seed',
                records=result, frozen_gate_checks=224)


def rule90():
    c = expanding_seed(8192, 90)
    assert c == bytes([1])+bytes(8191)
    assert c[:256] == scalar_seed(256, 90)
    for k in range(1, 13):
        n = 1 << k
        e, d = ordered_levels([1-2*v for v in c[n:2*n]])
        assert e == [n*(1 << j) for j in range(k+1)]
        assert d == [0]*k
    return dict(evidence='U+C', domain='Rule90 lone seed; symbolic all-time proof in report',
                finite_steps=len(c), shells=12,
                result='Every normalized energy is 1; every contrast loss is 0.',
                unchanged_controls=unchanged_rule90_control())


def main():
    result = dict(scope='P2 remains open; no seed-specific ladder rung established.',
                  frozen_ladder_sha256=LADDER_SHA, exhaustive=exhaustive(),
                  seed=seed_records(), squared_mean_witness=squared_mean_witness(),
                  rule90=rule90())
    encoded = json.dumps(result, indent=2)+'\n'
    destination = HERE/'p2-ordered-energy-audit.json'
    if destination.exists():
        assert destination.read_text() == encoded
    else:
        destination.write_text(encoded)
    print(json.dumps(dict(artifact=str(destination),
                          sha256=hashlib.sha256(encoded.encode()).hexdigest(),
                          exhaustive=result['exhaustive'],
                          zero_loss_steps=result['seed']['zero_loss_steps'],
                          scope=result['scope']), indent=2))


if __name__ == '__main__':
    main()
