"""Exact controls for history locality, gap completion, and ordered defects.

No frontier census. All-length claims have algebraic proofs in the report.
Small complete transfer graphs and constructed originals check those proofs.
The existing length-24 predicate supplies a separate finite coding certificate.
Every subprocess has an external wall timeout; no incomplete count is accepted.
"""
from __future__ import annotations

from functools import cache
import hashlib
import importlib.util
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ORACLE = HERE / "panel/cert33.py"


def oracle():
    spec = importlib.util.spec_from_file_location("locality_cert33", ORACLE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.direct_step


def column_step(q, symbol, n):
    previous, a, b = q & 1, symbol >> 1, symbol & 1
    out = a
    for j in range(n):
        pair = (q >> (2*j + 1)) & 3
        v = (pair & 1) ^ (previous | b)
        u = (pair >> 1) ^ (v | a)
        out |= (2*u + v) << (2*j + 1)
        previous, a, b = pair >> 1, u, v
    return out


def column_inverse(q, symbol, old_high, n):
    assert q & 1 == symbol >> 1
    new_a, new_b, previous = symbol >> 1, symbol & 1, old_high
    out = old_high
    for j in range(n):
        pair = (q >> (2*j + 1)) & 3
        u, v = pair >> 1, pair & 1
        a = u ^ (v | new_a)
        b = v ^ (previous | new_b)
        out |= (2*a + b) << (2*j + 1)
        previous, new_a, new_b = a, u, v
    return out


def origin(n, beta):
    return 1 + sum((2 + beta) << (2*j + 1) for j in range(n))


def signature(tape):
    # Carry every already appended cell; each new terminal guard is exact.
    suffix, previous, result = (), 0, 0
    for j, scalar in enumerate(tape):
        matches = []
        for pair in range(4):
            u, v, a_previous = pair >> 1, pair & 1, previous
            output = []
            for x in suffix:
                a, b = x >> 1, x & 1
                v ^= a_previous | b
                u ^= v | a
                a_previous = a
                output.append(2*u + v)
            if u == v == scalar:
                matches.append((pair, tuple(output + [3 - scalar])))
        assert len(matches) == 1
        pair, suffix = matches[0]
        result |= pair << (2*j + 1)
        previous = pair >> 1
    return result


def check_originals(records, direct):
    """Independent bit-plane replay, grouped only by original length/depth."""
    groups = {}
    for word, tape in records:
        groups.setdefault((len(word), len(tape)), []).append((word, tape))
    attempts = calls = 0
    for (r, n), rows in groups.items():
        one = (1 << len(rows)) - 1
        a = [sum((word[i] >> 1) << j for j, (word, _) in enumerate(rows))
             for i in range(r)]
        b = [sum((word[i] & 1) << j for j, (word, _) in enumerate(rows))
             for i in range(r)]
        for t in range(n):
            a, b, guards, scalar = direct(a, b, one)
            expected = sum(int(tape[t]) << j for j, (_, tape) in enumerate(rows))
            assert guards == one and scalar == expected
            attempts += len(rows)
            calls += 1
    return {"originals": len(records), "actual_successful_updates": attempts,
            "frozen_bit_plane_calls": calls, "all_intermediate_guards_checked": True}


def graph_certificate(n):
    size = 2 * 4**n
    delta = [[column_step(q, symbol, n) for symbol in range(4)] for q in range(size)]
    inverse_checks = 0
    for target in range(size):
        for low, old_high in product(range(2), repeat=2):
            symbol = 2*(target & 1) + low
            source = column_inverse(target, symbol, old_high, n)
            assert source & 1 == old_high
            assert delta[source][symbol] == target
            inverse_checks += 1
    assert delta[0][0] == 0
    full = (1 << size) - 1
    reach = [1 << q for q in range(size)]
    exponent = 0
    while any(row != full for row in reach):
        assert exponent < 2*(size - 1)
        reach = [reach[a] | reach[b] | reach[c] | reach[d] for a, b, c, d in delta]
        exponent += 1
    return delta, {"depth": n, "states": size,
                   "fixed_symbol_inverse_checks": inverse_checks,
                   "exact_primitivity_exponent": exponent,
                   "all_depth_proof_bound": 2*(size - 1)}


def bridge(prefix, suffix, tape, gap, delta):
    n = len(tape)
    q = origin(n, prefix[0] & 1)
    for symbol in prefix[1:]:
        q = delta[q][symbol]
    target = signature(tuple(map(int, tape)))
    if suffix:
        target |= suffix[-1] >> 1
        for j in reversed(range(len(suffix))):
            old_high = suffix[j-1] >> 1 if j else 0
            target = column_inverse(target, suffix[j], old_high, n)
    can = [{target}]
    for _ in range(gap):
        previous = can[-1]
        can.append({x for x, edges in enumerate(delta) if any(y in previous for y in edges)})
    assert q in can[gap]
    middle = []
    for remaining in reversed(range(gap)):
        symbol = next(x for x in range(4) if delta[q][x] in can[remaining])
        middle.append(symbol)
        q = delta[q][symbol]
    word = tuple(prefix) + tuple(middle) + tuple(suffix)
    assert word[:len(prefix)] == tuple(prefix)
    assert not suffix or word[-len(suffix):] == tuple(suffix)
    return word


def gap_controls(direct):
    graphs, records, saved = [], [], {}
    prefixes = ((2, 0, 1), (3, 2, 0), (2, 3, 3), (3, 1, 2))
    suffixes = ((3, 0, 1, 2), (0, 2, 3, 1), (1, 0, 0, 3), (2, 3, 1, 0))
    for n in range(1, 5):
        delta, row = graph_certificate(n)
        saved[n] = delta, row
        graphs.append(row)
        for tape_bits in product(range(2), repeat=n):
            tape = "".join(map(str, tape_bits))
            for prefix, suffix in zip(prefixes, suffixes):
                word = bridge(prefix, suffix, tape, row["exact_primitivity_exponent"], delta)
                records.append((word, tape))
    # All eight assignments to three scattered ORIGINAL bits, with the gap
    # chosen outside them. This is a control of the general pigeonhole proof.
    delta, row = saved[2]
    gap = row["exact_primitivity_exponent"]
    r = 1 + 4*gap
    positions = [gap, 2*gap, 3*gap]
    masked = []
    for values in product(range(2), repeat=3):
        word = [2] + [0]*(r - 1)
        for position, value in zip(positions, values):
            word[position] = value
        actual = bridge(word[:3*gap + 1], (), "00", gap, delta)
        assert [actual[i] & 1 for i in positions] == list(values)
        assert len(actual) == r
        records.append((actual, "00"))
        masked.append("".join(map(str, actual)))
    return {"complete_graphs": graphs, "independent_replay": check_originals(records, direct),
            "scattered_bit_control": {"r": r, "original_low_sites": positions,
                                      "tape": "00", "originals": masked}}


def defect_controls(direct):
    checks = 0
    for c, delta, xp, yp, xa, xb, yb in product(range(2), repeat=7):
        actual_x = ((xp ^ (1-c)) ^ ((yp ^ (1-c)) | (c ^ delta ^ xa))) ^ c
        actual_y = ((yp ^ (1-c)) ^ (((1-c) ^ delta ^ xb) | (c ^ delta ^ yb))) ^ c
        predicted_x = xp ^ ((c ^ yp) & ((1-c) ^ delta ^ xa))
        predicted_y = yp ^ ((c ^ delta ^ xb) & ((1-c) ^ delta ^ yb))
        assert (actual_x, actual_y) == (predicted_x, predicted_y)
        checks += 1
    family = []
    for k in (1, 2, 3, 7, 16):
        word = (3,) + (2,)*(4*k - 1)
        a, b, alive, scalar = direct([x >> 1 for x in word], [x & 1 for x in word], 1)
        assert alive == 1 and scalar == 0
        first = tuple(2*x + y for x, y in zip(a, b))
        assert first == (3, 0)*(2*k) + (3,)
        a, b, alive, scalar = direct(a, b, 1)
        assert alive == scalar == 1
        second = tuple(2*x + y for x, y in zip(a, b))
        assert second == (3, 2, 1, 0)*k + (3, 2)
        profiles = []
        for state, q in ((first, 0), (second, 1)):
            high, low = [], []
            for d in range(1, len(state)):
                expected = q ^ ((d-1) & 1)
                symbol = state[-1-d]
                if symbol >> 1 != expected:
                    high.append(d)
                if symbol & 1 != expected:
                    low.append(d)
            profiles.append((high, low))
        assert profiles[0] == ([], [])
        assert profiles[1] == ([d for d in range(1, 4*k+2) if d % 4 in (0, 3)], [])
        family.append({"k": k, "original_length": 4*k,
                       "high_defect_depths_after_switch": profiles[1][0]})
    return {"local_truth_table_cases": checks, "uniform_family_controls": family}


class Predicate:
    def __init__(self, model):
        self.model, self.nodes, self.root = model, model["nodes"], model["root"]
        self.m = model["variables"]
        for index, (var, low, high) in enumerate(self.nodes[2:], 2):
            assert low < index and high < index and low != high
            assert self.nodes[low][0] > var and self.nodes[high][0] > var

    def count(self):
        @cache
        def below(f):
            if f < 2:
                return f
            var, low, high = self.nodes[f]
            return ((below(low) << (self.nodes[low][0]-var-1))
                    + (below(high) << (self.nodes[high][0]-var-1)))
        return below(self.root) << self.nodes[self.root][0]

    def member(self, mask, value):
        @cache
        def possible(f):
            if f < 2:
                return bool(f)
            var, low, high = self.nodes[f]
            bit = 1 << (self.m-1-var)
            if mask & bit:
                return possible(high if value & bit else low)
            return possible(low) or possible(high)
        if not possible(self.root):
            return None
        assignment, f = value, self.root
        while f >= 2:
            var, low, high = self.nodes[f]
            bit = 1 << (self.m-1-var)
            choose_high = bool(value & bit) if mask & bit else not possible(low)
            if choose_high:
                assignment |= bit
            f = high if choose_high else low
        assert f == 1
        return assignment

    def projection(self, start, width):
        mask = ((1 << width)-1) << start
        return [x for x in range(1 << width) if self.member(mask, x << start) is not None]


def word_from_bits(x, r=24):
    return (2 + (x & 1),) + tuple(2*((x >> (2*i-1)) & 1) + ((x >> (2*i)) & 1)
                                  for i in range(1, r))


def envelope_count(allowed, width):
    # Exact join of overlapping windows: states retain their shared bits.
    dp = [1] * (1 << (width-1))
    for options in allowed:
        following = [0] * len(dp)
        for block in options:
            following[block >> 1] += dp[block & (len(dp)-1)]
        dp = following
    return sum(dp)


def coding_certificate(direct):
    with tempfile.TemporaryDirectory(prefix="rule30-locality-") as directory:
        binary = Path(directory) / "predicate"
        subprocess.run(["c++", "-std=c++17", "-O2", "-Wall", "-Wextra", "-pedantic",
                        str(HERE / "history_locality_certificate.cpp"), "-o", str(binary)],
                       check=True, timeout=20, capture_output=True, text=True)
        run = subprocess.run([str(binary)], check=True, timeout=15, capture_output=True, text=True)
    models = [json.loads(line) for line in run.stdout.splitlines()]
    assert len(models) == 2
    expected = (380628720, 55885140)
    records, rows = [], []
    for model, count in zip(models, expected):
        p = Predicate(model)
        assert p.count() == int(model["count"]) == count
        windows = []
        for width in range(1, 8):
            allowed = [p.projection(start, width) for start in range(p.m-width+1)]
            bound = envelope_count(allowed, width)
            assert bound >= count
            windows.append({"width": width, "envelope_count": bound,
                            "allowed_patterns_by_start": allowed if width == 7 else None})
            if width == 7:
                witnesses = set()
                for start, choices in enumerate(allowed):
                    for x in (choices[0], choices[-1]):
                        witnesses.add(p.member(((1 << width)-1) << start, x << start))
                records.extend((word_from_bits(x), model["tape"]) for x in sorted(witnesses))
        rows.append({"tape": model["tape"], "original_length": 24,
                     "exact_original_count": count, "predicate_nodes": len(p.nodes),
                     "predicate_sha256": hashlib.sha256(json.dumps(model, sort_keys=True).encode()).hexdigest(),
                     "sliding_window_envelopes": windows})
    assert [x["envelope_count"] for x in rows[0]["sliding_window_envelopes"][:4]] == [2**47]*4
    bounds = [x["envelope_count"] for x in rows[1]["sliding_window_envelopes"]]
    assert bounds == [2199023255552, 927712935936, 193273528320,
                      26491944960, 11638652832, 6462124236, 2947869792]
    assert bounds[5] > 2**32 >= bounds[6]
    assert bounds[2]**2 * 2**15 <= 2**94  # epsilon=1/2, c=1, this finite tape only.
    p = Predicate(models[1])
    cuts, blocks, upper = [0, 5, 16, 17, 28, 37, 47], [], 1
    for start, end in zip(cuts, cuts[1:]):
        choices = p.projection(start, end-start)
        upper *= len(choices)
        blocks.append({"start": start, "end_exclusive": end, "patterns": len(choices),
                       "allowed_values": choices})
    assert upper == 3857168160 < 2**32
    return {"predicates": rows, "disjoint_block_certificate": {
        "blocks": blocks, "product_upper_bound": upper,
        "one_bit_required_upper_bound": 2**32,
        "independence_assumed": False}, "independent_representatives": check_originals(records, direct)}


def main():
    started = time.monotonic()
    direct = oracle()
    defects = defect_controls(direct)
    gaps = gap_controls(direct)
    coding = coding_certificate(direct)
    sources = [Path(__file__).resolve(), HERE / "history_locality_certificate.cpp",
               HERE / "guarded_history_bdd.cpp", ORACLE]
    result = {"schema": "rule30.history-locality-certificate.v1", "complete": True,
              "scope": {"unrestricted_counting_bound_proved": False,
                        "unrestricted_counting_bound_refuted": False,
                        "mortality_or_period_two_exclusion_proved": False,
                        "seed_reachability_claimed": False,
                        "uniform_gap_completion_proof": "RESULTS-history-locality-obstruction.md",
                        "bounded_arity_predicate_envelopes_obstructed": True},
              "ordered_defects": defects, "gap_completion": gaps, "finite_coding": coding,
              "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sources}}
    (HERE / "history-locality-certificate.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "graph_depths": [1, 4],
                      "gap_replay": gaps["independent_replay"],
                      "coding_replay": coding["independent_representatives"],
                      "seven_bit_window_upper_bound": 2947869792,
                      "disjoint_block_upper_bound": 3857168160,
                      "elapsed_seconds": round(time.monotonic()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
