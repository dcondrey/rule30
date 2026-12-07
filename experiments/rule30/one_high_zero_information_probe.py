"""Bounded exact tests of the proposed fixed-high-row epsilon=1/8 estimate.

All positions of one original high zero are tested at 48 selected lengths.
The four effective low-bit choices represent all original low rows, with
their exact weights. This is finite evidence, not an all-length certificate.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
from cumulative_history_transfer import load_oracle
from weighted_history_endpoints import step, repeats


def scalar_tape(r, hole, case):
    word = [2] * r
    word[0] = 2 + (case >> 1)
    word[hole] = 0
    if hole + 1 < r:
        word[hole + 1] |= case & 1
    tape = ""
    for _ in range(80):
        result = step(word)
        if result is None:
            return tape
        word, scalar = result
        tape += str(scalar)
    raise RuntimeError("Scalar control lifetime cap reached")


def lane_tape(history, hole, case):
    mask = 1 << (4 * (hole - 1) + case)
    tape = ""
    for alive, scalar in history:
        if not alive & mask:
            break
        tape += str(int(bool(scalar & mask)))
    return tape


def main():
    started = time.monotonic()
    oracle = load_oracle()
    lengths = sorted({base + offset
                      for base in (943, 984, 1240, 2008, 3288, 4056)
                      for offset in (-2, -1, 0, 1, 2, 8, 16, 64)})
    rows, cases, controls, best = [], 0, 0, (0, None)
    for r in lengths:
        if time.monotonic() - started > 30:
            raise RuntimeError("Probe time cap reached; incomplete")
        lanes = 4 * (r - 1)
        one = (1 << lanes) - 1
        a = [one] + [one ^ (15 << (4 * (i - 1))) for i in range(1, r)]
        b = [(one // 15) * 12, 0] + [10 << (4 * (i - 2)) for i in range(2, r)]
        live, history = one, []
        for _ in range(80):
            a, b, ok, scalar = oracle(a, b, one)
            live &= ok
            if not live:
                break
            history.append((live, scalar))
        else:
            raise RuntimeError("Probe lifetime cap reached; no mortality verdict")
        for hole in (1, r // 2, r - 1):
            for case in range(4):
                assert lane_tape(history, hole, case) == scalar_tape(r, hole, case)
                controls += 1
        peak = 0
        for hole in range(1, r):
            counts = Counter()
            for case in range(4):
                tape = lane_tape(history, hole, case)
                for j in range(1, len(tape) + 1):
                    counts[tape[:j]] += 1
            for tape, count in counts.items():
                d = repeats(tape)
                peak = max(peak, d)
                # Conditional probability is count/4, including the duplicated
                # fictitious last low-bit choice when the hole is terminal.
                value = count**8 * 2**d
                assert value <= 4**8, (r, hole, tape, count, d)
                if value > best[0]:
                    best = value, {"original_length": r, "high_zero_position": hole,
                                   "successful_tape": tape, "repeats": d,
                                   "effective_low_choices": count, "all_effective_low_choices": 4,
                                   "eighth_power_weighted_ratio": str(Fraction(value, 4**8))}
        rows.append({"original_length": r, "high_rows": r - 1,
                     "effective_low_parameter_cases": lanes, "maximum_repeats": peak})
        cases += lanes
    assert cases == 402528 and best[0] == 4096
    witness = best[1]
    assert any(scalar_tape(witness["original_length"], witness["high_zero_position"], case)
               .startswith(witness["successful_tape"]) for case in range(4))
    sources = (Path(__file__).resolve(), HERE / "cumulative_history_transfer.py",
               HERE / "weighted_history_endpoints.py", HERE / "panel/cert33.py")
    result = {"schema": "rule30.one-high-zero-information-probe.v1", "complete": True,
              "scope": {"finite_selected_lengths_only": True, "all_high_zero_positions_at_those_lengths": True,
                        "all_original_low_rows_at_those_positions": True,
                        "all_length_one_zero_bound_proved": False,
                        "unrestricted_positive_rate_bound_proved": False, "seed_reachability_claimed": False},
              "proposed_conditional_epsilon": "1/8", "proposed_conditional_prefactor": 1,
              "effective_low_parameter_cases": cases, "scalar_control_comparisons": controls,
              "lengths": rows, "largest_observed_conditional_weight": witness,
              "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}}
    output = HERE / "one-high-zero-information-probe.json"
    output.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"complete": True, "finite_lengths": len(lengths),
                      "effective_low_parameter_cases": cases, "scalar_controls": controls,
                      "maximum_repeats_observed": max(row["maximum_repeats"] for row in rows),
                      "largest_weight_eighth_power": witness["eighth_power_weighted_ratio"],
                      "elapsed_seconds": round(time.monotonic() - started, 3)}, indent=2), flush=True)


if __name__ == "__main__":
    main()
