"""Bounded global-DP audit of the regular-profile propagation certificate.

This expands selected finite crops directly and checks their maskwise
inclusions with boolean_step's forward/backward path DP. It does not reuse
the regular-profile generator or the marked subset-product closure. The two
methods share the already checked local temporal channel kernel.

These controls are not an all-length proof or an original-frontier census.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from message_channel_dp import Budget, boolean_step

SOURCE = HERE / "regular-message-wave.json"
OUT = HERE / "regular-message-wave-independent.json"


def cropped_masks(profile, width, length, prefix):
    """Expand the displayed profile directly, without its generator."""
    full = (1 << (2*4**width))-1
    interface = [int(x, 16) for x in profile["interface_masks"]]
    tail = [int(x, 16) for x in profile["alternating_tail_masks"]]
    assert len(tail) == 2
    return [full if j < prefix else
            interface[j-prefix] if j < prefix+len(interface) else
            tail[(j-prefix-len(interface)) % 2]
            for j in range(length)]


def main():
    started = time.monotonic()
    prior = json.loads(SOURCE.read_text())
    budget = Budget(seconds=15)
    controls, mask_comparisons = [], 0
    for row in prior["widths"]:
        width = row["width"]
        profiles = row["proposed_profiles_R0_through_R10"]
        for transition in (0, 4, 5, 7, 9):
            before, after = profiles[transition:transition+2]
            delta = after["universal_prefix"]-before["universal_prefix"]
            for n in sorted({width, width+1, 7, 10, 12}):
                prefixes = ([before["universal_prefix"]] if transition < 5 else [5, 7])
                for prefix in prefixes:
                    length = n-width+1
                    incoming = cropped_masks(before, width, length, prefix)
                    desired = cropped_masks(after, width, length, prefix+delta)
                    tables = [[(mask >> j) & 1 for j in range(2*4**width)]
                              for mask in incoming]
                    actual = boolean_step(tables, width, True, budget)
                    actual_masks = [sum(bit << j for j, bit in enumerate(table))
                                    for table in actual]
                    assert all(want & ~got == 0 for want, got in zip(desired, actual_masks)), (
                        width, transition, n, prefix)
                    mask_comparisons += length
                    controls.append({
                        "width": width, "transition": transition,
                        "temporal_depth": n, "universal_prefix": prefix,
                        "input_masks": list(map(hex, incoming)),
                        "desired_masks": list(map(hex, desired)),
                        "actual_robust_projection_masks": list(map(hex, actual_masks)),
                        "maskwise_inclusion": True,
                    })
    assert len(controls) == 80 and mask_comparisons == 440
    assert time.monotonic()-started < 15, "Incomplete: independent-audit wall cap"
    sources = (Path(__file__), HERE / "message_channel_dp.py", SOURCE)
    result = {
        "schema": "rule30.regular-message-wave-independent.v1",
        "complete": True,
        "scope": {"bounded_global_DP_crosscheck": True,
                  "all_length_proof_repeated_here": False,
                  "shared_local_channel_kernel": True,
                  "marked_subset_product_reused": False,
                  "original_frontiers_enumerated": False,
                  "original_counting_bound_proved": False,
                  "period_two_excluded": False},
        "cropped_profile_controls": len(controls),
        "bag_mask_comparisons": mask_comparisons,
        "all_inclusions_passed": True,
        "controls": controls,
        "DP_budget": budget.record(),
        "wall_cap_seconds": 15,
        "seconds": time.monotonic()-started,
        "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT),
                      "cropped_profile_controls": len(controls),
                      "bag_mask_comparisons": mask_comparisons,
                      "all_inclusions_passed": True,
                      "seconds": result["seconds"]}))


if __name__ == "__main__":
    main()
