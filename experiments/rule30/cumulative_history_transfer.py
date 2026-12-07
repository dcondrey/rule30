"""Exact spatial certificates for cumulative, fully guarded Z histories.

The default proves a bound for all original lengths, but only for tapes of
at most nine symbols. It does not prove unrestricted mortality. NumPy supplies
indexing; all certificate arithmetic uses integers (object arrays when needed).
No original-frontier census is run. The explicit counterexample family alone
is enumerated, then independently replayed through the frozen bit-plane oracle.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ORACLE = HERE / "panel/cert33.py"
SHARP_NUMERATOR = 2**24
SHARP_DENOMINATOR = 24561


def load_oracle():
    spec = importlib.util.spec_from_file_location("history_transfer_cert33", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def origin(n, beta):
    """Column after reading the first legal symbol 2+beta."""
    return 1 + sum((2 + beta) << (2 * j + 1) for j in range(n))


def signature(tape):
    """Unique required bulk column, retaining every chronological guard.

    The returned integer has free bit A_0 unset. The two accepting states are
    this integer and this integer + 1. Suffixes grow and are never reset.
    """
    suffix = []
    previous_high = 0  # Irrelevant on the first, empty-suffix step.
    column = 0
    for j, scalar in enumerate(tape):
        candidates = []
        for pair in range(4):
            u, v, p = pair >> 1, pair & 1, previous_high
            emitted = []
            for symbol in suffix:
                a, b = symbol >> 1, symbol & 1
                v ^= p | b
                u ^= v | a
                p = a
                emitted.append(2 * u + v)
            if u == v == scalar:
                candidates.append((pair, emitted + [3 - scalar]))
        assert len(candidates) == 1, (tape, j)
        pair, suffix = candidates[0]
        column |= pair << (2 * j + 1)
        previous_high = pair >> 1
    return column


def graph(n):
    """The common 2*4**n-state graph and its four incoming edges per state.

    State bits: A_0, then n pairs 2*A_j+B_j, in increasing j.
    Incoming-edge labels are (old A_0, new B_0), including multiplicity.
    """
    states = np.arange(2 * 4**n, dtype=np.int64)
    delta = np.empty((len(states), 4), dtype=np.int64)
    for symbol in range(4):
        p = states & 1
        a, b = symbol >> 1, symbol & 1
        following = np.full(len(states), a, dtype=np.int64)
        for j in range(n):
            pair = (states >> (2 * j + 1)) & 3
            v = (pair & 1) ^ (p | b)
            u = (pair >> 1) ^ (v | a)
            following |= (2 * u + v) << (2 * j + 1)
            p, a, b = pair >> 1, u, v
        delta[:, symbol] = following

    incoming = np.empty_like(delta)
    for label in range(4):
        old_a, new_b = label >> 1, label & 1
        new_a = states & 1
        predecessor = np.full(len(states), old_a, dtype=np.int64)
        for j in range(n):
            pair = (states >> (2 * j + 1)) & 3
            u, v = pair >> 1, pair & 1
            a = u ^ (v | new_a)
            b = v ^ (old_a | new_b)
            predecessor |= (2 * a + b) << (2 * j + 1)
            old_a, new_a, new_b = a, u, v
        incoming[:, label] = predecessor
        # Checks the claimed inverse on every state, not sampled edges.
        input_symbol = 2 * (states & 1) + (label & 1)
        assert np.array_equal(delta[predecessor, input_symbol], states)
        assert np.all((predecessor & 1) == label >> 1)
    assert np.all(np.bincount(delta.ravel(), minlength=len(states)) == 4)
    return delta, incoming


def oracle_controls(oracle):
    """Small membership controls for the new graph, including rejected histories."""
    records = []
    for r in range(1, 5):
        for first in (2, 3):
            for tail in product(range(4), repeat=r - 1):
                word = (first,) + tail
                a, b = [x >> 1 for x in word], [x & 1 for x in word]
                tape = []
                for _ in range(9):
                    a, b, alive, scalar = oracle(a, b, 1)
                    if not alive:
                        break
                    tape.append(scalar)
                records.append((word, tuple(tape)))
    return records


def certify(n, controls, deadline, length_cap=48):
    delta, incoming = graph(n)
    targets = []
    for tape in product(range(2), repeat=n):
        q = signature(tape)
        d = sum(x == y for x, y in zip(tape, tape[1:]))
        targets.append((tape, q, d))
    by_signature = {q: tape for tape, q, _ in targets}
    assert len(by_signature) == 2**n
    for word, actual_tape in controls:
        q = origin(n, word[0] & 1)
        for symbol in word[1:]:
            q = int(delta[q, symbol])
        expected = actual_tape[:n] if len(actual_tape) >= n else None
        assert by_signature.get(q & ~1) == expected, (word, n)

    counts = np.zeros(len(delta), dtype=object)
    counts[origin(n, 0)] = counts[origin(n, 1)] = 1
    failures_three = []
    finite_checks = 0
    best_one = (Fraction(0), None)
    for r in range(1, length_cap + 1):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap reached; no completed certificate")
        total = 2 * 4 ** (r - 1)
        assert sum(counts) == total
        for tape, q, d in targets:
            count = int(counts[q] + counts[q + 1])
            # Exact epsilon=3/2 check, with no roots or floating point.
            assert count * count * 8**d <= total * total, (r, tape, count)
            # The sharp repeat factor for this bounded tape class is
            # (2**24/24561)**(1/6). Clear the sixth root exactly.
            assert (count**6 * SHARP_NUMERATOR**d
                    <= total**6 * SHARP_DENOMINATOR**d), (r, tape, count)
            finite_checks += 1
            ratio = Fraction(count * 2**d, total)
            record = {"initial_length": r, "tape": "".join(map(str, tape)),
                      "ancestors": count, "repeats": d}
            if ratio > best_one[0]:
                best_one = ratio, record
            if count * 3**d > total:
                failures_three.append({**record,
                    "weighted_ratio": str(Fraction(count * 3**d, total))})
        maximum = int(max(counts))
        # Four incoming edges imply max(v_{r+1}) <= 4 max(v_r).
        # This exact inequality certifies every r >= this cutoff, even for 4**D.
        if maximum * 4 ** (n - 1) <= 4 ** (r - 1):
            return {
                "tape_length": n, "column_states": len(delta),
                "inverse_edges_checked": 4 * len(delta),
                "signature_count": len(targets),
                "membership_controls": len(controls),
                "finite_length_tape_checks": finite_checks,
                "tail_cutoff": r, "maximum_column_count_at_cutoff": str(maximum),
                "normalized_column_ceiling": str(Fraction(maximum, 4 ** (r - 1))),
                "tail_four_power_bound_for_all_larger_lengths": True,
                "largest_one_power_ratio_in_finite_prefix": str(best_one[0]),
                "finite_prefix_maximizer": best_one[1],
                "three_power_failures_all_initial_lengths": failures_three,
            }
        counts = counts[incoming].sum(axis=1)
    raise RuntimeError(f"No tail certificate by length {length_cap}; inconclusive")


def verify_counterexample(oracle, deadline):
    """Count the whole family; replay all its members through an independent scan."""
    tape = (0, 0, 0, 0, 1, 1, 1, 1)
    r, n = 14, len(tape)
    delta, _ = graph(n)
    target = signature(tape)
    accept = np.zeros(len(delta), dtype=np.int64)
    accept[target:target + 2] = 1
    completions = [accept]
    # Each entry counts at most 4**13 paths, safely below the int64 ceiling.
    assert 4 ** (r - 1) < 2**63
    for _ in range(r - 1):
        completions.append(completions[-1][delta].sum(axis=1))
    expected = sum(int(completions[r - 1][origin(n, b)]) for b in (0, 1))
    assert expected == 196488
    assert expected * 3**6 > 2 ** (2 * r - 1)
    assert expected * SHARP_NUMERATOR == 2 ** (2 * r - 1) * SHARP_DENOMINATOR

    # Byte arrays avoid quadratic construction of the oracle's integer bit planes.
    planes = [bytearray((expected + 7) // 8) for _ in range(2 * r)]
    digest = hashlib.sha256()
    samples = []
    last_word = None
    visited = 0
    stack = [(origin(n, b), (2 + b,)) for b in (1, 0)]
    while stack:
        if visited % 1024 == 0 and time.monotonic() > deadline:
            raise RuntimeError("Time cap reached during witness verification")
        q, word = stack.pop()
        remaining = r - len(word)
        if remaining:
            for symbol in reversed(range(4)):
                following = int(delta[q, symbol])
                if completions[remaining - 1][following]:
                    stack.append((following, word + (symbol,)))
            continue
        assert q in (target, target + 1)
        text = "".join(map(str, word))
        # Lexicographic enumeration certifies that the replay has no duplicate starts.
        assert last_word is None or last_word < text
        last_word = text
        digest.update((text + "\n").encode("ascii"))
        if len(samples) < 4:
            samples.append(text)
        byte, bit = divmod(visited, 8)
        for k, symbol in enumerate(word):
            if symbol & 2:
                planes[2 * k][byte] |= 1 << bit
            if symbol & 1:
                planes[2 * k + 1][byte] |= 1 << bit
        visited += 1
    assert visited == expected
    samples.append(last_word)
    a = [int.from_bytes(planes[2 * k], "little") for k in range(r)]
    b = [int.from_bytes(planes[2 * k + 1], "little") for k in range(r)]
    all_lanes = (1 << expected) - 1
    full_tape = tape + (0, 1)
    endpoint = "2132030322103030303032"
    for j, scalar in enumerate(full_tape):
        a, b, alive, actual = oracle(a, b, all_lanes)
        assert alive == all_lanes
        assert actual == (all_lanes if scalar else 0)
        if j + 1 == n:
            assert len(a) == len(endpoint)
            for high, low, symbol in zip(a, b, map(int, endpoint)):
                assert high == (all_lanes if symbol >> 1 else 0)
                assert low == (all_lanes if symbol & 1 else 0)
    _, _, alive, _ = oracle(a, b, all_lanes)
    assert alive == 0
    return {
        "initial_length": r, "tape": "00001111", "ancestors": expected,
        "repeats": 6, "legal_original_frontiers": 2 ** (2 * r - 1),
        "three_power_weighted_count": expected * 3**6,
        "three_power_ratio": str(Fraction(expected * 3**6, 2 ** (2 * r - 1))),
        "one_power_ratio": str(Fraction(expected * 2**6, 2 ** (2 * r - 1))),
        "original_words_lexicographic_newline_sha256": digest.hexdigest(),
        "sample_original_words": samples,
        "oracle_original_starts_replayed": visited,
        "oracle_bit_plane_update_calls": len(full_tape) + 1,
        "common_endpoint_after_prescribed_tape": endpoint,
        "common_full_successful_tape": "0000111101",
        "all_die_on_following_update": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-symbols", type=int, choices=range(1, 10), default=9)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--output", type=Path, default=HERE / "cumulative-history-transfer.json")
    args = parser.parse_args()
    started = time.monotonic()
    deadline = started + args.seconds
    oracle = load_oracle()
    controls = oracle_controls(oracle)
    # These exact comparisons place the sharp factor strictly between sqrt(8) and 3.
    assert 8**3 * SHARP_DENOMINATOR < SHARP_NUMERATOR < 3**6 * SHARP_DENOMINATOR
    records = []
    for n in range(1, args.max_symbols + 1):
        record = certify(n, controls, deadline)
        records.append(record)
        print(f"tape length {n}: all starting lengths certified; "
              f"tail cutoff {record['tail_cutoff']}", flush=True)
    witness = verify_counterexample(oracle, deadline)
    result = {
        "schema": "rule30.cumulative-history-transfer.v1", "complete": True,
        "scope": {"all_original_lengths": True, "max_tape_length": args.max_symbols,
                  "proved_squared_bound": "|C_r(alpha)|^2 * 8^D <= 2^(4r-2)",
                  "proved_repeat_factor": "(2^24/24561)^(1/6)",
                  "repeat_factor_sharp_for_scope": args.max_symbols >= 8,
                  "unrestricted_counting_candidate_proved": False,
                  "unrestricted_mortality_proved": False, "seed_reachability_claimed": False},
        "by_tape_length": records, "three_power_counterexample": witness,
        "arithmetic": "integer only; NumPy object arrays for unbounded path counts",
        "source_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (Path(__file__).resolve(), ORACLE)},
    }
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "max_tape_length": args.max_symbols,
                      "all_original_lengths": True, "oracle_witness_starts": witness["ancestors"],
                      "elapsed_seconds": round(time.monotonic() - started, 3),
                      "output": str(args.output)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
