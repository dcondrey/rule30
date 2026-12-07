#!/usr/bin/env python3
"""Exact finite controls for the third-frequency walk and sufficient excursions.

No seed cache, new seed simulation, fitted exponent, or actual-seed asymptotic
claim. Pair (a,b) denotes a+b*omega, omega=exp(-2*pi*i/3).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

ROOTS = ((1, 0), (0, 1), (-1, -1))


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def norm2(a):
    return a[0] * a[0] - a[0] * a[1] + a[1] * a[1]


def sums(word):
    value = (0, 0)
    result = [value]
    for t, bit in enumerate(word):
        sign = 1 - 2 * bit
        value = add(value, tuple(sign * x for x in ROOTS[t % 3]))
        result.append(value)
    return result


def word_string(word):
    return "".join(map(str, word))


def finite_word_checks(max_length=12):
    word_checks = spread_checks = parity_checks = robust_checks = 0
    nonconstant_triples = [u for u in product((0, 1), repeat=3) if len(set(u)) == 2]
    for length in range(max_length + 1):
        for word in product((0, 1), repeat=length):
            trace = sums(word)
            residue_signs = [sum(1 - 2 * word[t] for t in range(r, length, 3))
                             for r in range(3)]
            independent = (residue_signs[0] - residue_signs[2],
                           residue_signs[1] - residue_signs[2])
            assert independent == trace[-1]
            word_checks += 1

            # Exact block-time count formula and hexagon norm comparison.
            m = length // 3
            counts = [sum(word[t] for t in range(r, 3 * m, 3)) for r in range(3)]
            x, y = counts[2] - counts[0], counts[2] - counts[1]
            spread = max(counts) - min(counts)
            assert spread == max(abs(x), abs(y), abs(x - y))
            assert trace[3 * m] == (2 * x, 2 * y)
            pair_square = 2 * sum((counts[r] - counts[s]) ** 2
                                  for r in range(3) for s in range(r + 1, 3))
            assert norm2(trace[3 * m]) == pair_square
            assert 3 * spread * spread <= pair_square <= 4 * spread * spread
            assert norm2(sub(trace[-1], trace[3 * m])) <= 3
            spread_checks += 1

            # Nonzero at lengths 1 or 2 mod 3 is automatic for EVERY word.
            if length % 3:
                expected_parity = (1, int(length % 3 == 2))
                assert tuple(v % 2 for v in trace[-1]) == expected_parity
                assert norm2(trace[-1]) >= 1
                parity_checks += 1

            if length and length % 3 == 0:
                for triple in nonconstant_triples:
                    errors = sum(word[t] != triple[t % 3] for t in range(length))
                    margin = m - errors
                    if margin > 0:
                        assert norm2(trace[-1]) >= 4 * margin * margin
                        robust_checks += 1
    return {"all_binary_words_length_0_through": max_length,
            "direct_vs_residue_sum_checks": word_checks,
            "hexagon_spread_and_remainder_checks": spread_checks,
            "automatic_nonzero_checks": parity_checks,
            "positive_margin_robust_power_checks": robust_checks}


def charged_power_checks():
    triples = list(product((0, 1), repeat=3))
    steps = {}
    tests = 0
    prefixes = [u for length in range(5) for u in product((0, 1), repeat=length)]
    for triple in triples:
        charge = sums(triple)[-1]
        steps[word_string(triple)] = charge
        assert norm2(charge) == (0 if len(set(triple)) == 1 else 4)
        if len(set(triple)) == 1:
            continue
        for exponent in range(1, 9):
            for prefix in prefixes:
                word = prefix + triple * exponent
                trace = sums(word)
                start, end = trace[len(prefix)], trace[-1]
                assert norm2(sub(end, start)) == 4 * exponent * exponent
                assert max(norm2(start), norm2(end)) >= exponent * exponent
                tests += 1
    return {"triplet_steps": steps, "nonconstant_triples": 6,
            "repetition_exponents": [1, 8], "all_prefix_lengths": [0, 4],
            "arbitrary_phase_endpoint_checks": tests}


def bounded_controls():
    triple_cases = active_cases = 0
    for choice in product((0, 1), repeat=8):
        tripled = tuple(bit for bit in choice for _ in range(3))
        trace = sums(tripled)
        assert all(trace[t] == (0, 0) for t in range(0, len(tripled) + 1, 3))
        assert max(map(norm2, trace)) <= 1
        triple_cases += 1

        active = tuple(bit for letter in choice for bit in
                       ((0, 1, 1, 1, 0, 0) if letter == 0 else (1, 0, 0, 0, 1, 1)))
        trace = sums(active)
        assert all(trace[t] == (0, 0) for t in range(0, len(active) + 1, 6))
        assert all(sum(active[t:t + 6]) == 3 for t in range(0, len(active), 6))
        assert all(len(set(active[t:t + 3])) == 2 for t in range(0, len(active), 3))
        assert max(map(norm2, trace)) == 4
        active_cases += 1

    # Finite controls for the explicitly described aperiodic constructions.
    choices = tuple(bit for run in range(1, 33)
                    for bit in ((1,) * run + (0,) * run))
    triple_long = tuple(bit for bit in choices for _ in range(3))
    active_long = tuple(bit for letter in choices for bit in
                        ((0, 1, 1, 1, 0, 0) if letter == 0 else (1, 0, 0, 0, 1, 1)))
    assert max(map(norm2, sums(triple_long))) == 1
    assert max(map(norm2, sums(active_long))) == 4
    assert sum(triple_long) * 2 == len(triple_long)
    assert sum(active_long) * 2 == len(active_long)

    constant_trace = sums((1,) * (4 ** 6))
    for k in range(7):
        assert constant_trace[4 ** k] == (-1, 0)
    return {"arbitrary_eight_letter_tripled_cases": triple_cases,
            "arbitrary_eight_letter_all_active_cases": active_cases,
            "tripled_control": "c_(3n+r)=a_n; S(3m)=0 and |S(N)|<=1",
            "all_active_control": "a_n chooses 011100 or 100011; S(6m)=0 and |S(N)|<=2",
            "aperiodic_choice_definition": "a=1^1 0^1 1^2 0^2 1^3 0^3 ...",
            "finite_construction_runs_checked": 32,
            "finite_tripled_bits": len(triple_long),
            "finite_all_active_bits": len(active_long),
            "constant_one_control_four_adic_k_range": [0, 6],
            "scope": "Infinite claims follow from zero-charge block algebra, not the finite lengths."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("third-frequency-walk-audit.json"))
    args = parser.parse_args()
    result = {"status": "PASS", "omega": "exp(-2*pi*i/3)",
              "sign": "s_t=1-2*c_t", "finite_words": finite_word_checks(),
              "charged_powers": charged_power_checks(),
              "bounded_controls": bounded_controls(),
              "theorem_scopes": {
                  "hexagon": "sqrt(3)*spread<=|S(3m)|<=2*spread, with remainder<=sqrt(3)",
                  "robust_power": "A length3m factor within e errors of a nonconstant triple power forces max endpoint amplitude>=m-e",
                  "independent_times": "Unbounded S(N) somewhere plus S(N_k)=o(N_k) on any divergent subsequence excludes eventual periodicity",
                  "automatic_nonzero": "Every binary word has S(N)!=0 if N is not divisible by3; no unboundedness follows",
              },
              "actual_seed_scanned": False,
              "actual_seed_lower_bound_proved": False,
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"status": result["status"], "finite_words": result["finite_words"],
                      "charged_power_endpoint_checks": result["charged_powers"]["arbitrary_phase_endpoint_checks"],
                      "actual_seed_lower_bound_proved": False}))


if __name__ == "__main__":
    main()
