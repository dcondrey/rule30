"""A composable four-choice original block identity merging after update three.

All six prefixes and four blocks below return the same three bulk memories.
Thus every original P B_1 ... B_m S has the same successful scalar tape as
3011 0**(4*m) S and, if it survives three updates, the same third image.
This preserves every actual chronological guard, including growing births.

At original length 87, m=20 and S=000 construct 6*4**20 distinct ancestors
of tape 001001111. This is neither the complete ancestor count nor a uniform
bound in cumulative repeats. No original-frontier census is performed.
"""
from __future__ import annotations

import hashlib
from itertools import product
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, step
from constant_high_history_certificate import column_step
from lower_multiplicity_certificate import bulk

OUT = HERE / "three-update-block-family.json"
PREFIXES = tuple(tuple(map(int, s)) for s in
                 ("3011", "3030", "3031", "3111", "3130", "3131"))
BLOCKS = tuple(tuple(map(int, s)) for s in ("0000", "0101", "0120", "0121"))
MEMORIES = ((0, 0, 0), (0, 1, 0), (0, 0, 0))
TAPE = "001001111"


def text(word):
    return "".join(map(str, word))


def frozen_bulk(word, oracle):
    """Use the frozen engine as a bulk scan, removing only its birth symbol."""
    aa, bb, _, _ = oracle([x >> 1 for x in word], [x & 1 for x in word], 1)
    result = tuple(2*a+b for a, b in zip(aa[:-1], bb[:-1]))
    return result, (aa[-2], bb[-2], word[-1] >> 1)


def local_certificate(oracle):
    prefixes, blocks = [], []
    for prefix in PREFIXES:
        current, scans = prefix, []
        for j, memory in enumerate(MEMORIES):
            following, exit_memory = bulk(current)
            assert frozen_bulk(current, oracle) == (following, exit_memory)
            assert exit_memory == memory
            scans.append({"bulk_depth": j+1, "output": text(following),
                          "exit_memory": exit_memory})
            current = following
        assert [row["output"] for row in scans] == ["3210", "3031", "3210"]
        q = 0
        for x in prefix:
            q = column_step(q, 3, x)
        assert q == 8
        prefixes.append({"prefix": text(prefix), "three_layer_column": q,
                         "scans": scans})

    # Exhaust only the 256 possible LOCAL four-symbol blocks in this context.
    complete_choices = []
    for block in product(range(4), repeat=4):
        q, output = 8, []
        for x in block:
            q = column_step(q, 3, x)
            output.append(q >> 5)
        if q == 8 and output == [3, 2, 1, 0]:
            complete_choices.append(block)
    assert tuple(complete_choices) == BLOCKS

    for block in BLOCKS:
        current, scans = block, []
        frozen_current = PREFIXES[0]+block
        for j, memory in enumerate(MEMORIES):
            following, exit_memory = bulk(current, memory)
            assert exit_memory == memory
            # The actual four-symbol prefix establishes the nonzero incoming
            # memory at depth two; the frozen engine itself starts from zero.
            frozen_current, frozen_memory = frozen_bulk(frozen_current, oracle)
            assert frozen_current[4:] == following and frozen_memory == memory
            scans.append({"bulk_depth": j+1, "incoming_memory": memory,
                          "output": text(following), "exit_memory": exit_memory})
            current = following
        assert current == (3, 2, 1, 0)
        blocks.append({"block": text(block), "scans": scans})
    return {"prefixes": prefixes, "blocks": blocks,
            "complete_local_blocks_checked": 4**4,
            "incoming_and_outgoing_three_layer_column": 8,
            "common_third_bulk_block": "3210", "frozen_bulk_scans": 30}


def guarded_trajectory(original, oracle, length=9):
    current, tape, rows = original, "", []
    for j in range(length):
        result = oracle_step(current, oracle)
        assert result == step(current) and result is not None
        current, scalar = result
        tape += str(scalar)
        rows.append({"update": j+1, "scalar": scalar, "image": text(current)})
    return tape, rows


def r87_controls(oracle):
    base = PREFIXES[0]+(0,)*83
    tape, baseline = guarded_trajectory(base, oracle)
    assert tape == TAPE
    fixed_second = "303"+"13"*42+"03"
    assert baseline[1]["image"] == fixed_second
    rows = [{"role": "baseline", "original": text(base), "original_length": 87,
             "guarded_tape": tape, "trajectory": baseline}]
    for block in BLOCKS[1:]:
        original = PREFIXES[0]+block+(0,)*79
        tape, trajectory = guarded_trajectory(original, oracle)
        assert len(original) == 87 and tape == TAPE
        merged = [j+1 for j, row in enumerate(trajectory)
                  if row["image"] == baseline[j]["image"]]
        assert merged == list(range(3, 10))
        assert trajectory[1]["image"] != fixed_second
        rows.append({"role": "additional_original", "original": text(original),
                     "original_length": 87, "guarded_tape": tape,
                     "first_merger_with_baseline": 3, "outside_baseline_two_step_fiber": True,
                     "trajectory": trajectory})

    # A few mixed product choices check full chronological guards across
    # block boundaries; the product theorem itself follows from the local loop.
    products = []
    for i, prefix in enumerate(PREFIXES):
        choices = tuple((i+j) % 4 for j in range(20))
        original = prefix+tuple(x for b in choices for x in BLOCKS[b])+(0,)*3
        tape, trajectory = guarded_trajectory(original, oracle)
        assert len(original) == 87 and tape == TAPE
        assert trajectory[2:] == baseline[2:]
        products.append({"prefix": text(prefix), "block_choices": list(choices),
                         "original": text(original), "guarded_tape": tape,
                         "third_image": trajectory[2]["image"]})
    return {"originals_with_complete_nine_update_records": rows,
            "mixed_product_controls": products,
            "independent_guarded_update_checks": 9*(len(rows)+len(products)),
            "constructed_distinct_original_count": 6*4**20,
            "count_is_complete_history_class_size": False}


def main():
    started = time.monotonic()
    oracle = load_oracle()
    local = local_certificate(oracle)
    controls = r87_controls(oracle)
    assert time.monotonic()-started < 10, "Incomplete: certificate wall cap"
    sources = (Path(__file__), HERE / "panel/cert33.py",
               HERE / "aperiodic_mortality_audit.py",
               HERE / "constant_high_history_certificate.py",
               HERE / "lower_multiplicity_certificate.py")
    result = {
        "schema": "rule30.three-update-block-family.v1", "complete": True,
        "scope": {"all_length_guard_preserving_block_identity_proved": True,
                  "injective_product_encoding_proved": True,
                  "r87_constructed_ancestor_lower_bound_proved": True,
                  "complete_r87_ancestor_count_claimed": False,
                  "general_D11_bound_proved": False,
                  "uniform_cumulative_repeat_rate_proved": False,
                  "unrestricted_mortality_proved": False,
                  "period_two_excluded": False},
        "family": {"original": "P B_1 ... B_m S",
                   "prefixes": list(map(text, PREFIXES)), "blocks": list(map(text, BLOCKS)),
                   "parameters": "m >= 0; fixed arbitrary finite suffix S",
                   "baseline": "3011 0^(4m) S", "original_length": "4+4m+len(S)",
                   "constructed_distinct_originals": "6*4^m",
                   "history_statement": "Every successful baseline tape prefix is realized by all constructed originals; on three successes their third images coincide."},
        "proof": [
            "The six legal prefixes share their first bulk output and all three terminal scan memories.",
            "Each block preserves all three incoming scan memories and has the same third bulk output as 0000.",
            "After arbitrary block concatenation and the common original suffix, all three bulk terminal memories agree.",
            "The first guard and scalar therefore agree, so its appended birth agrees. At row two, identical incoming boundary memory scans that identical birth and gives the same second guard, scalar, and birth. Induction repeats this argument for the growing row-three birth suffix.",
            "Thus earlier failures are simultaneous; on three successes the entire third image agrees, and all later actual guarded updates agree.",
            "The prefix and each four-symbol block occupy disjoint fixed coordinates, so the six prefix choices and four choices per block encode 6*4^m distinct original words.",
        ],
        "local_certificate": local, "r87_tape": TAPE, "r87_controls": controls,
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    OUT.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "local_blocks_checked": local["complete_local_blocks_checked"],
                      "frozen_bulk_scans": local["frozen_bulk_scans"],
                      "independent_guarded_update_checks": controls["independent_guarded_update_checks"],
                      "r87_constructed_ancestor_count": controls["constructed_distinct_original_count"],
                      "uniform_repeat_rate_proved": False,
                      "seconds": round(time.monotonic()-started, 3)}))


if __name__ == "__main__":
    main()
