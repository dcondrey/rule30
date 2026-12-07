"""Finite seed and periodic-tail certificates for coupled message waves.

The inverse-front theorem lifts a checked depth-(B+1) core to every larger
temporal depth. A full inverse-memory return certifies the rest of the tail;
it is not inferred from a long finite prefix. No original census is run.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from message_channel_dp import Budget, boolean_step, initial_tables


def masks(tables):
    return [sum(1 << j for j, value in enumerate(table) if value)
            for table in tables]


def inverse_cascade(seed_steps, stop):
    """Scan alternating target pairs through B canonical inverse maps.

    Each inverse map selects old A0=new B0=0. Its memory is (old preceding
    high, target preceding high, target preceding low), initially all zero.
    """
    memories = [(0, 0, 0)] * seed_steps
    emitted, boundaries = [], [tuple(memories)]
    for layer in range(1, stop + 1):
        pair = 0 if layer % 2 else 3
        for level in range(seed_steps):
            old_a, new_a, new_b = memories[level]
            u, v = pair >> 1, pair & 1
            a = u ^ (v | new_a)
            b = v ^ (old_a | new_b)
            memories[level] = (a, u, v)
            pair = 2 * a + b
        emitted.append(pair)
        boundaries.append(tuple(memories))
    return emitted, boundaries


def packed_window(symbols):
    return sum(pair << (2 * j) for j, pair in enumerate(symbols))


def run():
    started = time.monotonic()
    budget = Budget(seconds=15)
    prior_path = HERE / "message-channel-dp.json"
    prior = json.loads(prior_path.read_text())
    records = []
    for width, seed_steps in ((2, 6), (3, 10)):
        core_depth = seed_steps + 1
        tape = "0" * core_depth
        tables = initial_tables(tape, width)
        for _ in range(seed_steps):
            tables = boolean_step(tables, width, False, budget)
        core_masks = masks(tables)
        probe = next(p for p in prior["robust_probes"]
                     if p["depth"] == 32 and p["bag_width"] == width)
        proposed = [int(x, 16) for x in probe["seed_records"][-1]["table_support_hex"]]
        core_bags = core_depth - width + 1
        assert proposed[:core_bags] == core_masks
        # These finite data propose a profile; the following checks establish
        # its continuation from a returning transducer state, not sampling.
        emitted, boundaries = inverse_cascade(seed_steps, core_depth + 4)
        assert boundaries[core_depth] == boundaries[core_depth + 2]
        assert emitted[core_depth:core_depth + 2] == [3, 0]
        assert emitted[core_depth + 2:core_depth + 4] == [3, 0]
        suffix = emitted[core_depth - width:core_depth]
        last_mask = 3 << (2 * packed_window(suffix))
        # The core already fixes its last width symbols; all subsequent
        # overlapping pin windows add exactly one next tail pin each.
        assert core_masks[-1] == last_mask
        continuation_masks = []
        for offset in range(2):
            end = core_depth + offset + 1
            window = emitted[end - width:end]
            continuation_masks.append(3 << (2 * packed_window(window)))
        # Match the proposed profile's complete two-state tail and the seam.
        assert all(mask == continuation_masks[j % 2]
                   for j, mask in enumerate(proposed[core_bags:]))
        records.append({
            "window_width": width, "seed_spatial_steps": seed_steps,
            "core_temporal_depth": core_depth,
            "core_support_masks_hex": [hex(x) for x in core_masks],
            "normalized_lower_amplitude": f"4^-{seed_steps}",
            "inverse_output_through_return": emitted,
            "inverse_memory_at_core_cut": boundaries[core_depth],
            "inverse_memory_two_layers_later": boundaries[core_depth + 2],
            "inverse_memory_return_verified": True,
            "core_last_pinned_window": suffix,
            "core_last_mask_hex": hex(last_mask),
            "next_two_pin_masks_hex": [hex(x) for x in continuation_masks],
            "full_depth_32_proposed_seed_profile": [hex(x) for x in proposed],
            "all_depth_base_lift_uses": "RESULTS-inverse-message-front.md section 3",
            "all_temporal_depths_at_least": core_depth,
        })
    assert time.monotonic() - started < 15
    sources = (Path(__file__), HERE / "message_channel_dp.py", prior_path,
               HERE.parents[1] / "docs/rule30/RESULTS-inverse-message-front.md")
    return {"complete": True,
            "scope": {"all_depth_seed_lower_profiles_certified": True,
                      "uniform_repeat_bound_proved": False,
                      "original_frontiers_enumerated": False},
            "proof": "The Boolean core is the exact support of the canonical integer message. Every positive integer is at least one. Divide by4^B. The inverse-front theorem factors every larger-depth message into this core and one fixed tail. The complete inverse-memory return proves the alternating tail forever. The last core bag pins its whole window, so each added pin bag is equivalent to exactly its new tail pin. This proves the same profile lower bound at every n>=B+1.",
            "records": records, "seconds": time.monotonic() - started,
            "sha256": {str(p): hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in sources}}


if __name__ == "__main__":
    result = run()
    (HERE / "message-wave-seed.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True,
                      "widths": [r["window_width"] for r in result["records"]],
                      "seconds": result["seconds"]}))
