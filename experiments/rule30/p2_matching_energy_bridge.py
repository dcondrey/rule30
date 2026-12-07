"""Exact controls for the matching/energy bridge and Hall collection formula.

No Rule 30 asymptotic assertion is tested or proved by this program.
Run: uv run python experiments/rule30/p2_matching_energy_bridge.py
"""
from functools import lru_cache
import itertools
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def matching_size(z, radius):
    """Exhaustive graph matching, independent of the FIFO implementation."""
    @lru_cache(None)
    def solve(mask):
        if not mask:
            return 0
        first = (mask & -mask).bit_length() - 1
        rest = mask ^ (1 << first)
        best = solve(rest)
        for other in range(first + 1, min(len(z), first + radius + 1)):
            if rest & (1 << other) and z[first] != z[other]:
                best = max(best, 1 + solve(rest ^ (1 << other)))
        return best
    return solve((1 << len(z)) - 1)


def hall_collections(z, radius, sign):
    """Maximize all interval families by weighted interval scheduling.

    Every interval is considered, including those not bounded by signs of
    the selected type. Its expanded interval is the occupied DP resource.
    """
    n = len(z)
    prefix = [0]
    for value in z:
        prefix.append(prefix[-1] + int(value == sign))
    ending = [[] for _ in range(n + 1)]
    single = 0
    for start in range(n):
        for end in range(start + 1, n + 1):
            left, right = max(0, start - radius), min(n, end + radius)
            selected = prefix[end] - prefix[start]
            opposite = right - left - (prefix[right] - prefix[left])
            weight = selected - opposite
            single = max(single, weight)
            ending[right].append((left, weight, start, end))
    dp, witnesses = [0] * (n + 1), [[] for _ in range(n + 1)]
    for right in range(1, n + 1):
        dp[right], witnesses[right] = dp[right - 1], witnesses[right - 1]
        for left, weight, start, end in ending[right]:
            if dp[left] + weight > dp[right]:
                dp[right] = dp[left] + weight
                witnesses[right] = witnesses[left] + [[start, end, weight]]
    return dp[n], single, witnesses[n]


def controls():
    words = graph_cases = energy_cases = 0
    for n in range(1, 11):
        for z in itertools.product((-1, 1), repeat=n):
            words += 1
            matchings = {}
            for radius in range(n + 1):
                matched = matching_size(z, radius)
                unmatched = n - 2 * matched
                matchings[radius] = unmatched
                plus, plus_single, _ = hall_collections(z, radius, 1)
                minus, minus_single, _ = hall_collections(z, radius, -1)
                assert plus == z.count(1) - matched
                assert minus == z.count(-1) - matched
                assert unmatched == plus + minus
                max_components = 1 + (n - 1) // (2 * radius + 1)
                assert plus <= max_components * plus_single
                assert minus <= max_components * minus_single
                for length in range(1, n + 1):
                    if n % length:
                        continue
                    block_sums = [sum(z[a:a + length]) for a in range(0, n, length)]
                    absolute = sum(abs(b) for b in block_sums)
                    energy = sum(b * b for b in block_sums)
                    assert absolute <= unmatched + 2 * radius * (n // length - 1)
                    assert energy <= unmatched * length + 2 * radius * (n - length)
                    energy_cases += 1
                graph_cases += 1
            for length in range(1, n + 1):
                if n % length:
                    continue
                block_sums = [sum(z[a:a + length]) for a in range(0, n, length)]
                absolute = sum(abs(b) for b in block_sums)
                energy = sum(b * b for b in block_sums)
                assert matchings[length - 1] <= absolute
                assert matchings[length - 1] ** 2 <= (n // length) * energy
    return dict(words=words, graph_and_hall_cases=graph_cases,
                matching_to_energy_checks=energy_cases)


def collection_witness():
    z = tuple(([1] * 4 + [-1] * 4) * 3)
    plus, plus_single, family = hall_collections(z, 1, 1)
    minus, minus_single, _ = hall_collections(z, 1, -1)
    assert plus == minus == 7 and plus_single == minus_single == 3
    return dict(word='++++----' * 3, R=1, N=len(z), U=plus + minus,
                positive_deficiency=plus, negative_deficiency=minus,
                largest_single_positive_deficiency=plus_single,
                largest_single_negative_deficiency=minus_single,
                maximizing_positive_family=family)


def slow_scale_examples():
    records = []
    for k in (8, 12, 16):
        n = 1 << k
        radius = 1 << (k // 2)
        run = 1 << ((k + k // 2) // 2)
        assert n % (2 * run) == 0 and run >= 2 * radius
        # All pairings must cross a run boundary; at most R cross each.
        # Matching R positions from each side attains all these bounds.
        unmatched = n - 2 * radius * (n // run - 1)
        records.append(dict(k=k, N=n, R=radius, H=run, M=run, U=unmatched))
    return records


def main():
    result = dict(scope='Universal exact theorems and synthetic controls; no seed decay claim.',
                  controls=controls(), collection_witness=collection_witness(),
                  slow_scale_examples=slow_scale_examples())
    output = HERE / 'p2-matching-energy-bridge.json'
    output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2), flush=True)


if __name__ == '__main__':
    main()
