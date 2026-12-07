"""Bounded exact causality controls on the actual itinerary seed orbit.

The all-length period-divisibility criterion is proved in the report.
This verifies only six prefix depths, using one 12-digit residue orbit
through 256 transitions. It neither fits nor asserts a finite-state decoder.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from p3_itinerary_conjugacy import k_digits


def verify():
    digits, cap = 12, 256
    current = [0]*digits
    periods = {}
    power_returns = []
    # Projecting a prefix-compatible permutation orbit gives the exact
    # shorter orbit. The first return to zero is its primitive period.
    for time in range(1, cap+1):
        current, _ = k_digits(current)
        initial_zeros = next((j for j, digit in enumerate(current) if digit), digits)
        for depth in range(1, initial_zeros+1):
            periods.setdefault(depth, time)
        if time & (time-1) == 0:
            assert initial_zeros < digits
            power_returns.append({'s': time.bit_length()-1, 'time': time,
                                  'alpha_s': initial_zeros,
                                  'first_nonzero_digit': current[initial_zeros]})
    assert periods == {1: 2, 2: 8, 3: 16, 4: 32, 5: 64, 6: 64,
                       7: 64, 8: 256, 9: 256, 10: 256, 11: 256}
    assert [r['alpha_s'] for r in power_returns] == [0, 1, 1, 2, 3, 4, 7, 7, 11]
    for previous, current in zip(power_returns, power_returns[1:]):
        assert current['alpha_s'] <= 2*previous['alpha_s']+1
    controls = []
    for k in range(1, 7):
        target = periods[k]
        source_full = periods.get(2*k)
        if source_full is not None:
            even_period = source_full//2
            assert even_period % target == 0
            controls.append({'output_digits': k, 'input_digits': 2*k,
                             'target_period': target, 'fine_K_period': source_full,
                             'fine_even_time_period': even_period,
                             'criterion': 'exact divisibility', 'passes': True})
        else:
            # Compatible binary permutations have power-of-two periods.
            # A return absent through256 therefore has period at least512.
            assert 2*k == 12 and 2*target <= 512
            controls.append({'output_digits': k, 'input_digits': 2*k,
                             'target_period': target, 'fine_K_period_lower_bound': 512,
                             'criterion': 'power-of-two period lower bound', 'passes': True})
    return {'precision_digits': digits, 'charged_K_transitions': cap,
            'charged_local_digit_transitions': digits*cap,
            'exact_prefix_periods': periods,
            'depth12_period_lower_bound': 512,
            'power_return_valuations': power_returns,
            'six_actual_causality_controls': controls}


def main():
    here = Path(__file__).resolve()
    result = {'schema': 'rule30.p3-actual-orbit-decoder-causality.v1',
              'verification': verify(),
              'all_length_theorem': 'Actual zero-orbit2-to1 prefix causality is equivalent to P_(2k)>P_k for all k, equivalently alpha_s<=2alpha_(s-1)+1 for all s.',
              'scope': 'The theorem is a criterion, not a proof its inequalities hold. Only output depths1 through6 and power valuations s0 through8 are checked. No finite-state or efficient decoder follows.',
              'source_sha256': {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in (here, here.with_name('p3_itinerary_conjugacy.py'))}}
    here.with_name('p3-actual-orbit-decoder-causality.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps({'status': 'PASS', 'actual_causality_depths': 6,
                      'K_steps': 256, 'local_digit_steps': 3072,
                      'exact_prefix_periods': result['verification']['exact_prefix_periods']}, indent=2))


if __name__ == '__main__':
    main()
