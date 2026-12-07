"""Exact obstruction to the proposed split-value high-bit encoders.

For r=87 and alpha=001001111, recover the complete six-member guarded
two-step fiber and refute a high-coordinate cube through one of its originals.
Also check the born-terminal ancestry obstruction and the valid FIRST-step
one-bit crash encoder. No general split inequality is proved or refuted.
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from aperiodic_mortality_audit import load_oracle, oracle_step, step
from canonical_ancestry_certificate import column
from lower_multiplicity_certificate import bulk

OUT = HERE / "split-encoder-obstruction.json"
TAPE = "001001111"
SECOND = tuple(map(int, "303" + "13"*42 + "03"))
WITNESS = tuple(map(int, "303" + "0"*84))
PREFIXES = ("3011", "3030", "3031", "3111", "3130", "3131")


def text(w):
    return "".join(map(str, w))


def complete_second_fiber():
    """Weighted inverse paths on ORIGINAL columns, then both terminal guards."""
    output = SECOND[:-2]
    layers, predecessors = [{(0, 0, 0, 0, 0): 1}], []
    for i, y in enumerate(output):
        following, back = {}, {}
        for q, count in layers[-1].items():
            for x in ((2, 3) if i == 0 else range(4)):
                qq, yy = column(q, x)
                if yy != y:
                    continue
                following[qq] = following.get(qq, 0) + count
                back.setdefault(qq, []).append((q, x))
        layers.append(following)
        predecessors.append(back)
    # Scalar 0 first requires u=v=0. The second birth scan complements
    # U,V, so scalar 0 second requires the bulk pair U=V=1.
    ends = [q for q in layers[-1] if q[1] == q[2] == 0 and q[3] == q[4] == 1]
    count = sum(layers[-1][q] for q in ends)
    assert count == 6
    originals = []

    def recover(i, q, backwards):
        if not i:
            originals.append(tuple(reversed(backwards)))
            return
        for old, x in predecessors[i-1][q]:
            recover(i-1, old, backwards + (x,))

    for q in ends:
        recover(len(output), q, ())
    originals.sort()
    assert [text(w) for w in originals] == [p + "0"*83 for p in PREFIXES]
    return originals, {"original_length": len(output), "count": count,
                       "first_two_scalars": "00", "second_image": text(SECOND),
                       "originals": [text(w) for w in originals],
                       "layers": [{"length": i, "weighted_states": list(layer.items())}
                                  for i, layer in enumerate(layers)]}


def checked_step(w, oracle, attempts):
    actual = oracle_step(w, oracle)
    assert actual == step(w)
    attempts[0] += 1
    return actual


def follow(w, oracle, attempts):
    records, tape, images = [], "", [w]
    for n, wanted in enumerate(TAPE, 1):
        result = checked_step(w, oracle, attempts)
        if result is None:
            _, (u, v, p) = bulk(w)
            assert u != v
            records.append({"update": n, "guard_passes": False,
                            "terminal_memory": [u, v, p]})
            return {"matches_tape": False, "stopping_update": n,
                    "reason": "failed_guard", "successful_matching_prefix": tape,
                    "records": records}, images
        w, scalar = result
        records.append({"update": n, "guard_passes": True, "scalar": scalar,
                        "output": text(w)})
        images.append(w)
        if scalar != int(wanted):
            return {"matches_tape": False, "stopping_update": n,
                    "reason": "different_scalar", "successful_matching_prefix": tape,
                    "records": records}, images
        tape += str(scalar)
    return {"matches_tape": True, "successful_matching_prefix": tape,
            "records": records}, images


def main():
    started = time.monotonic()
    oracle, attempts = load_oracle(), [0]
    originals, fiber = complete_second_fiber()
    controls = []
    baseline_images = None
    for w in originals:
        result, images = follow(w, oracle, attempts)
        assert result["matches_tape"] and images[2] == SECOND
        controls.append({"original": text(w), **result})
        if w == WITNESS:
            baseline_images = images
    assert baseline_images is not None and len(WITNESS) == 87

    flips, summaries = [], Counter()
    zero_loops = []
    for u in (0, 1):
        for v in (0, 1):
            output, memory = bulk((0,), (u, v, 0))
            assert output == (2*(u ^ v)+v,) and memory == (u ^ v, v, 0)
            zero_loops.append({"incoming": [u, v, 0], "output": output[0],
                               "outgoing": list(memory)})
    for i in range(1, len(WITNESS)):
        changed = WITNESS[:i] + (WITNESS[i] ^ 2,) + WITNESS[i+1:]
        result, _ = follow(changed, oracle, attempts)
        assert not result["matches_tape"], i
        expected_reason = "different_scalar" if i in range(4, 85, 2) else "failed_guard"
        assert result["reason"] == expected_reason and result["stopping_update"] == 1
        summaries[result["reason"], result["stopping_update"]] += 1
        flips.append({"original_high_index_zero_based": i,
                      "changed_original": text(changed), **result})
    assert len(flips) == 86

    born_changes = []
    for n in (2, 5, 7, 8, 9):
        current = baseline_images[n-1]
        changed = current[:-1] + (current[-1] ^ 2,)
        assert current[-1] in (2, 3) and changed[-1] in (0, 1)
        wanted = int(TAPE[n-1])
        actual = checked_step(changed, oracle, attempts)
        if wanted:
            assert actual == (baseline_images[n], wanted)
        else:
            assert actual is None
        born_changes.append({"update": n, "expected_scalar": wanted,
                             "actual_input_terminal": current[-1],
                             "changed_terminal": changed[-1],
                             "changed_state_has_any_successful_predecessor": False,
                             "same_next_image_despite_missing_ancestry": bool(wanted),
                             "changed_next_guard_fails": actual is None})

    crash_outputs = []
    for w in originals:
        changed = w[:-1] + (w[-1] ^ 2,)
        assert changed[0] >= 2
        assert checked_step(changed, oracle, attempts) is None
        crash_outputs.extend((text(w), text(changed)))
    assert len(set(crash_outputs)) == 12

    # The claimed crash-versus-alpha partition is false in general even
    # at a one-step horizon: both of these legal length-three inputs survive.
    partition_examples = []
    for word, scalar in (("201", 0), ("333", 1)):
        result = checked_step(tuple(map(int, word)), oracle, attempts)
        assert result is not None and result[1] == scalar
        partition_examples.append({"original": word, "scalar": scalar,
                                   "output": text(result[0]), "guard_passes": True})

    assert time.monotonic()-started < 30, "Incomplete: 30-second wall cap"
    sources = (Path(__file__), HERE / "panel/cert33.py",
               HERE / "aperiodic_mortality_audit.py",
               HERE / "canonical_ancestry_certificate.py",
               HERE / "lower_multiplicity_certificate.py")
    artifact = {
        "schema": "rule30.split-encoder-obstruction.v1", "complete": True,
        "scope": {"every_survivor_high_coordinate_cube_refuted": True,
                  "born_terminal_toggle_has_no_successful_ancestor_proved": True,
                  "first_step_one_bit_crash_encoder_verified": True,
                  "two_bit_repeat_crash_encoder_constructed": False,
                  "existence_of_any_two_bit_encoder_refuted": False,
                  "general_split_inequalities_proved": False,
                  "general_split_inequalities_refuted": False,
                  "period_two_excluded": False},
        "r": 87, "tape": TAPE, "D00": 2, "D11": 3,
        "complete_guarded_two_step_fiber": fiber,
        "original_guarded_controls": controls,
        "high_cube_counterexample": {"original": text(WITNESS),
                                     "allowed_original_high_flips": 86,
                                     "tape_preserving_single_high_flips": [],
                                     "maximum_original_high_coordinate_cube_dimension_through_this_word": 0,
                                     "outcome_counts": [{"reason": key[0], "update": key[1], "count": count}
                                                        for key, count in sorted(summaries.items())],
                                     "all_single_high_flips": flips},
        "zero_input_loop_identity": zero_loops,
        "born_terminal_changes": born_changes,
        "one_bit_first_step_crash_encoder_outputs": crash_outputs,
        "different_successful_tapes_partition_example": partition_examples,
        "independent_oracle_checked_attempts": attempts[0],
        "source_sha256": {str(p.relative_to(HERE)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sources},
    }
    OUT.write_text(json.dumps(artifact, indent=2)+"\n")
    print(json.dumps({"output": str(OUT), "high_cube_dimension_through_witness": 0,
                      "original_high_flips_checked": len(flips),
                      "independent_oracle_checked_attempts": attempts[0],
                      "outcome_counts": artifact["high_cube_counterexample"]["outcome_counts"],
                      "general_split_proved": False,
                      "seconds": round(time.monotonic()-started, 3)}, indent=2))


if __name__ == "__main__":
    main()
