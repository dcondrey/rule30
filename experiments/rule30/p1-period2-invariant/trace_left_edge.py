#!/usr/bin/env python3
"""Frozen radius-eight trace/left-support-edge audit, not an all-row theorem."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from trace_tail_quotient import normalize


def trace(row: int, radius: int, horizon: int) -> int:
    result = 0
    for t in range(horizon):
        result = (result << 1) | ((row >> (radius + t)) & 1)
        row = (row << 2) ^ ((row << 1) | row)
    return result


def scalar_trace(seed: int, radius: int, horizon: int, rule: int = 30):
    row = {i - radius for i in range(seed.bit_length()) if (seed >> i) & 1}
    result = 0
    initial_left = min(row) if row else None
    for t in range(horizon):
        result = (result << 1) | (0 in row)
        if not row:
            continue
        if rule == 30:
            assert min(row) == initial_left - t
        lo, hi = min(row), max(row)
        row = {i for i in range(lo - 1, hi + 2)
               if (rule >> (4 * ((i - 1) in row) + 2 * (i in row) + ((i + 1) in row))) & 1}
    return result


def replay_pair(pair: tuple[int, int], radius: int, horizon: int):
    # Independent reflected packing: low bit is the RIGHTmost initial cell.
    width = 2 * radius + 1
    a, b = (int(f"{seed:0{width}b}"[::-1], 2) for seed in pair)
    for t in range(horizon):
        if ((a ^ b) >> (radius + t)) & 1:
            return t
        a = a ^ ((a << 1) | (a << 2))
        b = b ^ ((b << 1) | (b << 2))
    return None


def run():
    radius, horizon = 8, 128
    records = []
    first = {}
    different_edge = []
    left_half_samples = []
    collisions = same_left = 0
    canonicals = set()
    for seed in range(1, 1 << (2 * radius + 1)):
        word = trace(seed, radius, horizon)
        edge = (seed & -seed).bit_length() - 1 - radius
        records.append((word, edge, seed))
        canonicals.add(normalize(seed, -radius))
        if word in first:
            old_edge, old_seed = first[word]
            collisions += 1
            if old_edge != edge:
                different_edge.append((old_seed, seed))
            if (old_seed ^ seed) & ((1 << (radius + 1)) - 1):
                if len(left_half_samples) < 12:
                    left_half_samples.append((old_seed, seed))
            else:
                same_left += 1
        else:
            first[word] = edge, seed
    records.sort()
    bounds = []
    for r in range(1, radius + 1):
        allowed = ((1 << (2 * r + 1)) - 1) << (radius - r)
        subset = [record for record in records if not record[2] & ~allowed]
        maximum, witness = -1, None
        for left, right in zip(subset, subset[1:]):
            if left[1] == right[1]:
                continue
            difference = left[0] ^ right[0]
            if not difference:
                common = horizon
            else:
                common = horizon - difference.bit_length()
            if common > maximum:
                maximum, witness = common, (left[2], right[2])
        bounds.append({"radius": r, "maximum_common_prefix_different_left_edges": maximum,
                       "witness_rows_in_radius8_packing": witness})
        assert replay_pair(witness, radius, horizon) == maximum
        prefix_edges = {}
        for word, edge, seed in subset:
            prefix = word >> (horizon - maximum - 1)
            assert prefix not in prefix_edges or prefix_edges[prefix] == edge
            prefix_edges[prefix] = edge
    # Scalar truth-table controls; the complete census is not independently
    # re-enumerated by this much slower representation.
    samples = (1, 2, 3, 127, 256, 768, 2260, 3636, 4515, 7629, 65535, 131071)
    for seed in samples:
        assert scalar_trace(seed, radius, 40) == trace(seed, radius, 40)
    assert scalar_trace(1, 1, 40, 90) == scalar_trace(4, 1, 40, 90)
    assert scalar_trace(1, 1, 40) != scalar_trace(4, 1, 40)
    assert trace(256, radius, 128) == trace(768, radius, 128)
    assert scalar_trace(256, radius, 2, 90) != scalar_trace(768, radius, 2, 90)
    replays = [{"rows": pair, "first_mismatch": replay_pair(pair, radius, 4096)}
               for pair in different_edge]
    supplemental = [{"rows": pair, "first_mismatch": replay_pair(pair, radius, 4096)}
                    for pair in left_half_samples]
    return {"schema": "rule30-trace-left-edge-v1", "radius": radius,
            "horizon": horizon, "nonzero_rows": len(records), "trace_groups": len(first),
            "different_edge_pairs_against_group_representative": different_edge,
            "candidate_replays": replays, "bounds": bounds,
            "tail_normal_forms": len(canonicals), "collisions_against_representative": collisions,
            "same_initial_left_half": same_left,
            "posthoc_different_left_half_sample_replays": supplemental,
            "scalar_control_count": len(samples),
            "scope": "Bounded-support certificate only. The all-finite-row left-edge conjecture is open."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--output", type=Path)
    group.add_argument("--verify", type=Path)
    args = parser.parse_args()
    result = run()
    serialized = json.dumps(result, indent=2) + "\n"
    if args.verify:
        assert json.loads(serialized) == json.loads(args.verify.read_text())
        print("PASS frozen finite census and independent witness/control replays")
    else:
        args.output.write_text(serialized)
    print(json.dumps({key: result[key] for key in ("trace_groups", "tail_normal_forms", "bounds",
                     "posthoc_different_left_half_sample_replays")}, indent=2))


if __name__ == "__main__":
    main()
