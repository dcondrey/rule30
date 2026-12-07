"""Exact fixed-origin endpoint weights and a counterexample to epsilon=3/2.

All histories retain their original length and every guard. The main engine
joins weighted original prefixes to exact completion counts. The independent
engine recomputes transitions from representative original prefixes using the
frozen oracle, with no use of the main engine's transition or signature tables.
Neither engine enumerates all original frontiers.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from functools import cache
import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import graph, load_oracle, origin, signature


def repeats(tape):
    return sum(a == b for a, b in zip(tape, tape[1:]))


def step(word):
    u = v = previous = 0
    output = []
    for symbol in word:
        a, b = symbol >> 1, symbol & 1
        v ^= previous | b
        u ^= v | a
        previous = a
        output.append(2 * u + v)
    return (tuple(output + [3 - v]), v) if u == v else None


def oracle_step(word, oracle):
    a, b, alive, scalar = oracle([x >> 1 for x in word], [x & 1 for x in word], 1)
    return (tuple(2 * x + y for x, y in zip(a, b)), scalar) if alive else None


def history_suffix(tape):
    """The last 2*n-1 fields after n successful emissions, including birth cells."""
    history = tuple(map(int, reversed(tape)))

    @cache
    def high(d, j):
        if d == 0:
            return 1
        if d == 1:
            return history[j]
        return high(d - 1, j) ^ (low(d - 1, j) | high(d - 2, j + 1))

    @cache
    def low(d, j):
        if d == 0:
            return 1 ^ history[j]
        if d == 1:
            return history[j]
        return low(d - 1, j) ^ (high(d - 1, j + 1) | low(d - 2, j + 1))

    return tuple(2 * high(d, 0) + low(d, 0) for d in reversed(range(2 * len(tape) - 1)))


def decode(value, length):
    return tuple((value >> (2 * (length - j - 1))) & 3 for j in range(length))


def synchronized_endpoint(r, tape):
    """Reconstruct the unique endpoint from a successful tape of length >= r."""
    n = len(tape)
    assert n >= r >= 1
    tail = history_suffix(tape)
    if n > r:
        return tail[-(r + n):]
    # At n=r only the origin is outside the reconstructed suffix. Its low
    # bit is recovered from b_1=1 XOR beta, valid on every successful image.
    beta = 1 ^ (tail[0] & 1)
    return (2 + beta,) + tail


def synchronization_controls(oracle, deadline):
    """Small new controls for the all-length no-further-filtering theorem."""
    classes = {}
    initial_words = 0
    for r in range(1, 7):
        for first in (2, 3):
            for tail in product(range(4), repeat=r - 1):
                if time.monotonic() > deadline:
                    raise RuntimeError("Time cap in synchronization controls")
                word, tape = (first,) + tail, ""
                initial_words += 1
                for _ in range(30):
                    result = oracle_step(word, oracle)
                    if result is None:
                        break
                    word, scalar = result
                    tape += str(scalar)
                    classes.setdefault((r, tape), Counter())[word] += 1
                    if len(tape) >= r:
                        assert word == synchronized_endpoint(r, tape)
                else:
                    raise RuntimeError("Lifetime cap in synchronization controls")
    checks = 0
    for (r, tape), endpoints in classes.items():
        if len(tape) >= max(1, r - 1):
            for beta in (0, 1):
                assert sum((w[0] & 1) == beta for w in endpoints) <= 1
        if len(tape) >= r:
            assert len(endpoints) == 1
            parent_count = sum(endpoints.values())
            for scalar in "01":
                children = classes.get((r, tape + scalar))
                if children:
                    assert sum(children.values()) == parent_count
                    checks += 1
    sharp = classes[3, "00"]
    assert {"".join(map(str, w)): c for w, c in sharp.items()} == {"21303": 6, "30303": 2}
    return {"initial_lengths": [1, 6], "original_words": initial_words,
            "nonempty_history_classes": len(classes),
            "nonempty_extensions_after_synchronization_checked": checks,
            "r_minus_one_need_not_synchronize": {
                "r": 3, "tape": "00",
                "endpoint_counts": {"".join(map(str, w)): c for w, c in sharp.items()}}}


def weighted_prefixes(n, wanted, delta, deadline, cap=100_000):
    """G_m(q,y): count every original m-prefix with column q and bulk output y."""
    groups = {(origin(n, beta), 2 + beta): 1 for beta in (0, 1)}
    saved, rows = {}, []
    for m in range(1, max(wanted) + 1):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap reached; prefix count incomplete")
        assert sum(groups.values()) == 2 * 4 ** (m - 1)
        rows.append({"prefix_length": m, "weighted_records": len(groups),
                     "original_prefixes": str(sum(groups.values()))})
        if m in wanted:
            saved[m] = groups
        if m == max(wanted):
            break
        following = Counter()
        for (q, output), multiplicity in groups.items():
            for target in delta[q]:
                target = int(target)
                symbol = (target >> (2 * n - 1)) & 3
                following[target, 4 * output + symbol] += multiplicity
        if len(following) > cap:
            raise RuntimeError("Prefix record cap reached; inconclusive")
        groups = following
    return saved, rows


def completions(tape, incoming):
    """All original completions of length n-1 to the full guarded signature."""
    q = signature(tuple(map(int, tape)))
    counts = {q: 1, q + 1: 1}
    for _ in range(len(tape) - 1):
        preceding = Counter()
        for q, multiplicity in counts.items():
            for predecessor in incoming[q]:
                preceding[int(predecessor)] += multiplicity
        counts = preceding
    return counts


def endpoint_weights(r, tape, groups, incoming):
    n = len(tape)
    m = r - n + 1
    assert m >= 1
    tail = history_suffix(tape)
    continuation_counts = completions(tape, incoming)
    endpoints = Counter()
    for (q, prefix), multiplicity in groups.items():
        if q in continuation_counts:
            endpoint = decode(prefix, m) + tail
            assert len(endpoint) == r + n
            endpoints[endpoint] += multiplicity * continuation_counts[q]
    return endpoints


def endpoint_itinerary(endpoint, prior_tape, oracle, cap=80):
    tape, word, states = prior_tape, endpoint, [endpoint]
    checked = 0
    for _ in range(cap):
        following = step(word)
        assert following == oracle_step(word, oracle)
        checked += 1
        if following is None:
            return tape, states, checked
        word, scalar = following
        tape += str(scalar)
        states.append(word)
    raise RuntimeError("Lifetime cap reached; no mortality verdict")


def independent_endpoint_count(endpoint, tape, oracle, deadline):
    """An oracle-built weighted language; no call to graph/origin/signature.

    A column record is sufficient to extend any representative prefix in its
    class. Each retained edge is recomputed by n entire bulk oracle scans of
    that representative with the new original input symbol appended.
    """
    n, r = len(tape), len(endpoint) - len(tape)

    def column_and_output(word):
        a, b = [x >> 1 for x in word], [x & 1 for x in word]
        q = a[-1]
        for j in range(n):
            a, b, _, _ = oracle(a, b, 1)
            # Bulk prefixes are total. Their local guard is not the full guard.
            a.pop()
            b.pop()
            q |= (2 * a[-1] + b[-1]) << (2 * j + 1)
        return q, tuple(2 * x + y for x, y in zip(a, b))

    counts, representatives = {}, {}
    for first in (2, 3):
        q, output = column_and_output((first,))
        if output == endpoint[:1]:
            counts[q] = 1
            representatives[q] = (first,)
    edges, widths = 0, [len(counts)]
    for m in range(2, r + 1):
        if time.monotonic() > deadline:
            raise RuntimeError("Time cap reached in independent count")
        following, next_representatives = Counter(), {}
        for q, multiplicity in counts.items():
            for symbol in range(4):
                word = representatives[q] + (symbol,)
                target, output = column_and_output(word)
                edges += 1
                if output[-1] == endpoint[m - 1]:
                    assert output == endpoint[:m]
                    following[target] += multiplicity
                    next_representatives[target] = word
        counts, representatives = following, next_representatives
        widths.append(len(counts))
    # The independent engine imposes actual guards here, not a copied signature.
    accepted, examples, accepted_columns = 0, [], []
    for q, multiplicity in counts.items():
        initial = word = representatives[q]
        for scalar in map(int, tape):
            result = oracle_step(word, oracle)
            if result is None or result[1] != scalar:
                break
            word = result[0]
        else:
            if word == endpoint:
                accepted += multiplicity
                accepted_columns.append(q)
                examples.append("".join(map(str, initial)))
    return {"ancestors": accepted, "oracle_recomputed_edges": edges,
            "column_class_widths": widths, "accepted_terminal_columns": accepted_columns,
            "example_original_words": examples}


def verify_witness(r, target, endpoints, oracle, deadline):
    n = 9
    prior = target[:n]
    prefix_counts = Counter()
    classes = []
    selected = []
    checked = 0
    for endpoint, weight in sorted(endpoints.items()):
        full_tape, states, calls = endpoint_itinerary(endpoint, prior, oracle)
        checked += calls
        classes.append({"endpoint": "".join(map(str, endpoint)),
                        "original_ancestors": weight, "full_scalar_tape": full_tape})
        for k in range(n, len(target) + 1):
            if full_tape.startswith(target[:k]):
                prefix_counts[target[:k]] += weight
        if full_tape.startswith(target):
            independent = independent_endpoint_count(endpoint, prior, oracle, deadline)
            assert independent["ancestors"] == weight
            selected.append({"endpoint": "".join(map(str, endpoint)),
                             "original_ancestors": weight, "independent_count": independent,
                             "states_from_time_n": ["".join(map(str, w)) for w in states],
                             "full_scalar_tape": full_tape})
    count = prefix_counts[target]
    assert count == sum(row["original_ancestors"] for row in selected)
    d, total = repeats(target), 2 ** (2 * r - 1)
    assert count * count * 8**d > total * total
    assert count * 2**d <= total
    first_plateau = next(k for k in range(n, len(target) + 1)
                         if prefix_counts[target[:k]] == count)
    assert all(prefix_counts[target[:k]] == count
               for k in range(first_plateau, len(target) + 1))
    return {"initial_length": r, "full_target_tape": target, "tape_length": len(target),
            "repeats": d, "ancestors": count, "legal_original_frontiers": str(total),
            "epsilon_three_halves_squared_ratio": str(Fraction(count * count * 8**d, total * total)),
            "one_bit_weighted_ratio": str(Fraction(count * 2**d, total)),
            "counts_along_target_prefixes": dict(prefix_counts),
            "constant_ancestor_set_from_prefix": target[:first_plateau],
            "repeats_during_unchanged_ancestor_set": d - repeats(target[:first_plateau]),
            "endpoint_classes_after_nine_updates": classes,
            "selected_endpoints": selected, "future_update_oracle_comparisons": checked}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--output", type=Path, default=HERE / "weighted-history-endpoints.json")
    args = parser.parse_args()
    started = time.monotonic()
    deadline = started + args.seconds
    n = 9
    oracle = load_oracle()
    synchronization = synchronization_controls(oracle, deadline)
    delta, incoming = graph(n)
    snapshots, prefix_rows = weighted_prefixes(n, {14, 16}, delta, deadline)
    requests = [(22, "00011111111111000"), (24, "00011100001111111100")]
    witnesses = []
    for r, target in requests:
        m = r - n + 1
        endpoints = endpoint_weights(r, target[:n], snapshots[m], incoming)
        witnesses.append(verify_witness(r, target, endpoints, oracle, deadline))
    assert [row["ancestors"] for row in witnesses] == [4919292, 55885140]
    assert witnesses[1]["repeats_during_unchanged_ancestor_set"] == 8
    sources = (Path(__file__).resolve(), HERE / "cumulative_history_transfer.py", HERE / "panel/cert33.py")
    result = {"schema": "rule30.weighted-history-endpoints.v1", "complete": True,
              "scope": {"epsilon_three_halves_with_c_one_refuted": True,
                        "one_bit_candidate_refuted": False,
                        "arbitrary_prefactor_positive_rate_refuted": False,
                        "unrestricted_mortality_proved": False, "seed_reachability_claimed": False},
              "prefix_count_records": prefix_rows, "witnesses": witnesses,
              "synchronization_controls": synchronization,
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    args.output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "witness_ancestor_counts": [w["ancestors"] for w in witnesses],
                      "largest_prefix_record_count": max(x["weighted_records"] for x in prefix_rows),
                      "uncharged_repeats_in_length_24_family": 8,
                      "elapsed_seconds": round(time.monotonic() - started, 3),
                      "output": str(args.output)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
