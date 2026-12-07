"""Exact obstruction to a single temporal suffix-window upper message.

Retain original A0 and the final k temporal pairs, maximize over all earlier
pairs after each normalized spatial transfer. With at least three forgotten
layers, the envelope becomes identically one after at most2(4**k-1) transfers.
The uniform proof uses the existing all-depth connectivity theorem; this file
checks its new local ingredients and bounded independent direct transfers.
"""
from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
OUT = HERE / "terminal-window-message-certificate.json"
IDENTITY = (0, 1, 2, 3)
CONSTANTS = {(0, 0), (0, 2), (0, 3), (1, 0), (1, 1), (1, 2)}


def local(p, u, v, x):
    a, b = x >> 1, x & 1
    vv = v ^ (p | b)
    uu = u ^ (vv | a)
    return 2*uu + vv


def next_channels(channels):
    return {(u, tuple(local(p, u, v, x) for x in function))
            for p, function in channels for u, v in product((0, 1), repeat=2)}


def channel_certificate():
    stable, rows, witnesses = [], [], {}
    for A0 in (0, 1):
        states = {(A0, IDENTITY)}
        levels = [sorted(states)]
        for _ in range(4):
            states = next_channels(states)
            levels.append(sorted(states))
        assert levels[3] == levels[4]
        assert len(levels[3]) == (22 if A0 == 0 else 10)
        stable.append(set(levels[3]))
        rows.append({"original_A0": A0, "levels_zero_through_four": levels})
        for pairs in product(range(4), repeat=3):
            p, function = A0, IDENTITY
            for uv in pairs:
                u, v = uv >> 1, uv & 1
                function = tuple(local(p, u, v, x) for x in function)
                p = u
            if len(set(function)) == 1:
                witnesses.setdefault((A0, p, function[0]), pairs)
        assert {(p, c) for a, p, c in witnesses if a == A0} == CONSTANTS
    constants = {(p, (c,)*4) for p, c in CONSTANTS}
    assert next_channels(constants) == constants
    # If the entering low bit is one, the old boundary high is OR-masked.
    odd_cases = 0
    for u, v, x in product((0, 1), (0, 1), (1, 3)):
        assert local(0, u, v, x) == local(1, u, v, x)
        odd_cases += 1
    return stable, {
        "exact_channel_levels": rows,
        "three_layer_constant_witnesses": [
            {"original_A0": a, "old_boundary_high": p, "constant_entering_pair": c,
             "three_old_pairs": pairs} for (a, p, c), pairs in sorted(witnesses.items())],
        "constant_channel_set": sorted(CONSTANTS),
        "constant_closure_transitions_checked": 24,
        "odd_entering_symbol_OR_mask_cases": odd_cases,
    }


def retained_step(pairs, k, old_boundary_high, entering_pair):
    output, previous, incoming = 0, old_boundary_high, entering_pair
    for j in range(k):
        uv = (pairs >> (2*j)) & 3
        following = local(previous, uv >> 1, uv & 1, incoming)
        output |= following << (2*j)
        previous, incoming = uv >> 1, following
    return output


def actions(k, stable):
    return [[tuple(2*retained_step(q >> 1, k, p, function[x]) + (x >> 1)
                   for x in range(4)) for p, function in sorted(stable[q & 1])]
            for q in range(2*4**k)]


def compressed_update(message, transition_actions):
    return [max(sum(message[q] for q in action) for action in choices)
            for choices in transition_actions]


def full_column(q, n, x):
    """Independent explicit multi-layer column implementation for direct checks."""
    aa = [q & 1] + [(q >> (2*j)) & 1 for j in range(1, n+1)]
    bb = [0] + [(q >> (2*j-1)) & 1 for j in range(1, n+1)]
    new_a, new_b = [x >> 1], [x & 1]
    for j in range(1, n+1):
        new_b.append(bb[j] ^ (aa[j-1] | new_b[j-1]))
        new_a.append(aa[j] ^ (new_b[j] | new_a[j-1]))
    return new_a[0] + sum((2*new_a[j] + new_b[j]) << (2*j-1)
                          for j in range(1, n+1))


def project(q, forgotten):
    return 2*(q >> (2*forgotten+1)) + (q & 1)


def direct_actions(k):
    forgotten, n = 3, k+3
    transitions = [[] for _ in range(2*4**k)]
    for q in range(2*4**n):
        transitions[project(q, forgotten)].append(
            tuple(project(full_column(q, n, x), forgotten) for x in range(4)))
    return transitions


def bounded_checks(stable, deadline):
    rows = []
    for k in (1, 2, 3):
        assert time.monotonic() < deadline
        compressed = actions(k, stable)
        direct = direct_actions(k) if k <= 2 else None
        if direct is not None:
            assert all(set(a) == set(b) for a, b in zip(compressed, direct))
        control_rows = []
        for pairs in range(4**k):
            control_rows.append({retained_step(pairs, k, p, x)
                                 for p, x in CONSTANTS})
            assert control_rows[-1] == {retained_step(pairs, k, p, x)
                                       for p in (0, 1) for x in range(4)}
        all_times, comparisons = [], 0
        for target in range(4**k):
            message = [int(q >> 1 == target) for q in range(2*4**k)]
            denominator = 1
            for elapsed in range(1, 2*(4**k-1)+1):
                following = compressed_update(message, compressed)
                if direct is not None:
                    assert following == compressed_update(message, direct)
                    comparisons += 1
                message = following
                denominator *= 4
                assert max(message) <= denominator
                if min(message) == denominator:
                    break
            assert min(message) == denominator
            all_times.append(elapsed)
        assert max(all_times) == {1: 2, 2: 5, 3: 8}[k]
        rows.append({"retained_temporal_pairs": k, "compressed_states": 2*4**k,
                     "all_terminal_targets_checked": 4**k,
                     "worst_exact_collapse_time": max(all_times),
                     "collapse_time_for_each_target": all_times,
                     "universal_theorem_horizon": 2*(4**k-1),
                     "independent_full_column_depth": k+3 if direct else None,
                     "independent_message_updates_compared": comparisons})
    return rows


def main():
    started = time.monotonic()
    stable, certificate = channel_certificate()
    checks = bounded_checks(stable, started + 15)
    connectivity = HERE.parents[1] / "docs/rule30/RESULTS-history-transfer-mixing.md"
    result = {
        "scope": {"single_terminal_window_saturation_proved_all_k": True,
                  "minimum_of_overlapping_bags_excluded": False,
                  "desired_count_bound_refuted": False, "mortality_proved": False},
        "theorem": {"retained": "original A0 and last k temporal pairs",
                    "forgotten_temporal_pairs_at_least": 3,
                    "normalized_upper_after_horizon": "1",
                    "spatial_horizon": "r-1 >= 2*(4**k-1)",
                    "original_count_upper": "2^(2r-1)"},
        "local_channel_certificate": certificate, "bounded_direct_checks": checks,
        "source_sha256": {
            str(Path(__file__).relative_to(HERE)): hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            str(connectivity.relative_to(HERE.parents[1])): hashlib.sha256(connectivity.read_bytes()).hexdigest()},
        "elapsed_seconds": time.monotonic() - started}
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"stable_channel_counts": list(map(len, stable)),
                      "constant_channel_witnesses": len(certificate["three_layer_constant_witnesses"]),
                      "bounded_collapse_times": [row["worst_exact_collapse_time"] for row in checks],
                      "elapsed_seconds": result["elapsed_seconds"]}, indent=2))


if __name__ == "__main__":
    main()
